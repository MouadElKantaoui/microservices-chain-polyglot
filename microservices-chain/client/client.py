import httpx, json, sys                 # httpx = pour requêtes HTTP ; sys = pour récupérer les arguments

def main():
    # Si aucun argument → message par défaut, sinon on prend l'argument donné
    msg = "Bonjour microservices" if len(sys.argv) < 2 else " ".join(sys.argv[1:])

    # On envoie une requête POST au Gateway (port 8000)
    r = httpx.post("http://127.0.0.1:8000/api/chain", json={"message": msg})
    r.raise_for_status()                 # Si le Gateway renvoie une erreur → exception

    # On affiche la réponse JSON formatée
    print(json.dumps(r.json(), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
