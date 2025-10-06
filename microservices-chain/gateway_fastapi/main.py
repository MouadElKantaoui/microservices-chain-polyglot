from fastapi import FastAPI, HTTPException       # FastAPI pour l’API, HTTPException pour les erreurs
from pydantic import BaseModel                   # Pour valider les entrées JSON
import httpx                                     # Pour faire l'appel HTTP vers Service A
import datetime                                  # Pour horodater la trace finale

app = FastAPI()                                  # Création de l'application FastAPI

# Définition du format attendu en entrée (uniquement un message)
class ChainIn(BaseModel):
    message: str

@app.get("/ping")
def ping():
    return {"status": "gateway alive"}           # Vérifie que le Gateway tourne

@app.post("/api/chain")
async def chain(body: ChainIn):                  # Point d'entrée principal
    payload = {"message": body.message, "trace": []}  # On crée un premier payload avec message + trace vide
    try:
        timeout = httpx.Timeout(5.0, connect=2.0)    # Timeout de sécurité
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(                 # On envoie le message vers Service A
                "http://127.0.0.1:9001/stepA", json=payload
            )
            resp.raise_for_status()                   # Si A renvoie une erreur → exception
            data = resp.json()                        # On récupère la réponse JSON
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Service A unavailable: {e}")

    # Une fois la réponse finale obtenue → on ajoute une trace "gateway"
    data["trace"].append({
        "service": "gateway",
        "language": "Python",
        "info": {"final": True},
        "timestamp": datetime.datetime.utcnow().isoformat()
    })
    return data                                      # On renvoie au client la réponse finale
