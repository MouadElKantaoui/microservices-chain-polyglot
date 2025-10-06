from fastapi import FastAPI, HTTPException      # FastAPI pour créer l'API, HTTPException pour gérer les erreurs
from pydantic import BaseModel                  # Sert à définir et valider le format des données JSON
import httpx                                    # Librairie HTTP asynchrone pour appeler un autre service (ici C)
import datetime                                 # Pour ajouter un horodatage dans la trace

app = FastAPI()                                 # Création de l'application FastAPI

# On définit le format attendu pour les données reçues
class Payload(BaseModel):
    message: str                                # Le texte qui circule entre les services
    trace: list                                 # La liste des "traces" qui documente le parcours du message

@app.get("/ping")
def ping():
    return {"status": "Service B (Python) is alive"}  # Vérification que le service tourne

@app.post("/stepB")
async def step_b(payload: Payload):             # Endpoint principal de Service B
    try:
        # Transformation B : inverser le message
        reversed_msg = payload.message[::-1]    # [::-1] inverse une chaîne en Python

        # On ajoute une entrée dans la trace
        payload.trace.append({
            "service": "service-b",             # Nom du service
            "language": "Python",               # Langage utilisé
            "info": {"reversed": True},         # Info : on indique qu'on a inversé la chaîne
            "timestamp": datetime.datetime.utcnow().isoformat() # Horodatage UTC
        })

        # Maintenant on appelle le service C
        timeout = httpx.Timeout(5.0, connect=2.0) # Timeout (5s global, 2s pour établir la connexion)
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(           # Appel POST vers Service C
                "http://127.0.0.1:9003/stepC",  # Adresse de Service C
                json={"message": reversed_msg, "trace": payload.trace} # Données envoyées
            )
            resp.raise_for_status()             # Si Service C renvoie une erreur → exception
            return resp.json()                  # Sinon on renvoie la réponse de Service C

    except Exception as e:
        # Si Service C est indisponible ou plante → erreur HTTP 502
        raise HTTPException(status_code=502, detail=f"Service C unavailable: {e}")
