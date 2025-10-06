from fastapi import FastAPI              # On importe la classe FastAPI (pour créer l'API web)
from pydantic import BaseModel           # Pydantic sert à valider automatiquement les données envoyées en JSON
import datetime                          # Pour ajouter des horodatages (timestamps)

app = FastAPI()                          # On crée l'application FastAPI (obligatoire, c'est la variable 'app')

# Définition du format de données attendu
class Payload(BaseModel):                # La classe Payload définit la structure des requêtes JSON
    message: str                         # Champ obligatoire : un message (chaîne de caractères)
    trace: list                          # Champ obligatoire : une liste (utilisée pour suivre le parcours)

# Route GET /ping → pour tester si le service fonctionne
@app.get("/ping")
def ping():
    return {"status": "Service C (Python) is alive"}   # Renvoie une petite réponse JSON pour dire "je suis en vie"

# Route POST /stepC → le vrai travail du service
@app.post("/stepC")
def step_c(payload: Payload):            # FastAPI prend automatiquement un JSON et le convertit en Payload
    payload.trace.append({               # On ajoute une nouvelle "trace" dans la liste
        "service": "service-c",          # Nom du service (ici C)
        "language": "Python",            # Langage utilisé
        "info": {"appended_len": len(payload.message)}, # On enregistre la longueur du message
        "timestamp": datetime.datetime.utcnow().isoformat() # On ajoute la date/heure actuelle en format ISO
    })
    # On renvoie le message original (inchangé) et la liste des traces mises à jour
    return {"message": payload.message, "trace": payload.trace}
