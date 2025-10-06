import express from "express";     // Express = framework Node.js pour créer une API web
import axios from "axios";         // Axios = librairie pour faire des requêtes HTTP

const app = express();             // Création de l'application Express
app.use(express.json());           // Middleware pour accepter du JSON dans les requêtes

// Route GET /ping → pour vérifier que le service tourne
app.get("/ping", (req, res) => {
  res.json({ status: "Service A (Node) is alive" });
});

// Route POST /stepA → le cœur du service
app.post("/stepA", async (req, res) => {
  try {
    const { message, trace } = req.body ?? {};    // On récupère message et trace dans le JSON

    if (typeof message !== "string" || !Array.isArray(trace)) {
      return res.status(400).json({ detail: "Invalid payload" }); // Si mauvais format → erreur 400
    }

    const upper = message.toUpperCase();          // Transformation A : mettre en majuscules

    const newTrace = [                            // On ajoute une entrée à la trace
      ...trace,
      {
        service: "service-a",                     // Nom du service
        language: "JavaScript",                   // Langage utilisé
        info: { uppercased: true },               // Info : majuscules faites
        timestamp: new Date().toISOString(),      // Horodatage actuel
      },
    ];

    // On appelle Service B (port 9002)
    const resp = await axios.post("http://127.0.0.1:9002/stepB", {
      message: upper,
      trace: newTrace,
    });

    return res.json(resp.data);                   // On renvoie la réponse de B (qui lui appellera C)
  } catch (err) {
    return res.status(502).json({
      detail: "Service B unavailable", error: String(err)
    });
  }
});

app.listen(9001, () => console.log("Service A listening on http://127.0.0.1:9001"));
