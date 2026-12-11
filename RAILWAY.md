# Héberger l'assistant sur Railway

Même principe que l'outil RF1/RF2 (projet `outil-budget-rf`) et que le site vitrine
(projet `visualizedata-site`) : Railway construit le service avec **Railpack** depuis
GitHub, dans un sous-dossier du dépôt.

> Rien n'est déployé par cette PR. Elle ajoute seulement `app/Procfile` et ce guide.

## Réglages du service

| Réglage | Valeur |
| --- | --- |
| Projet | `visualizedata-site` (à côté du site) ou un projet `visualizedata-assistant` dédié |
| Source | `Alix09112000/visualizedata-assistant`, branche `main` |
| Root Directory | `/app` |
| Builder | Railpack (lit `requirements.txt` et `.python-version` → Python 3.12) |
| Start Command | `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true` (identique au `Procfile`) |
| Healthcheck Path | `/_stcore/health` |
| Healthcheck Timeout | 300 s (le premier démarrage importe pandas, scikit-learn, statsmodels) |
| Restart policy | On failure, 5 essais (comme l'API RF) |
| Réplicas | 1 — l'état de session Streamlit est en mémoire, ne pas multiplier |
| Domaine | « Generate Domain » → `…up.railway.app` |

Railway ne permet plus d'activer `railway.json` sur un nouveau service (Config as Code
déprécié, arrêt au 1er janvier 2027) : les réglages se font dans le service, pas dans
un fichier.

## Variables

| Variable | Obligatoire | Rôle |
| --- | --- | --- |
| `OPENAI_API_KEY` ou `GROQ_API_KEY` / `GEMINI_API_KEY` / `MISTRAL_API_KEY` / `OPENROUTER_API_KEY` | Non | Active le moteur IA ; sans clé, l'analyse locale fonctionne |
| `OPENAI_MODEL` | Non | `gpt-4o-mini` par défaut |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, `FEEDBACK_TO` | Non | Envoi des retours par e-mail (voir `OUVERTURE.md`) |

`PORT` est fourni par Railway. Aucun fichier `secrets.toml` n'est nécessaire (la
connexion Google n'est pas active dans le code).

## Différences avec Render

- Pas de mise en veille après 15 minutes comme sur l'offre gratuite de Render : plus de
  « réveil » d'une minute. Le message correspondant de la page d'accueil pourra être retiré.
- Facturation à l'usage (mémoire et CPU) sur l'abonnement Railway : à surveiller dans
  *Usage* les premiers jours. Si le coût compte plus que la disponibilité, l'option
  *Serverless* (mise en veille sans trafic) existe dans les réglages du service.
- Le service Render `visualizedata-assistant` est suspendu (facturation) : il peut être
  supprimé une fois Railway validé, et `render.yaml` retiré.

## Après la mise en ligne

1. Ouvrir `https://<domaine>/_stcore/health` → `ok`.
2. Charger les quatre exemples, poser une question à l'étape 3, télécharger le rapport.
3. Remplacer, dans `site/index.html`, les liens « Voir l'assistant IA » (qui mènent au
   contact depuis la suspension de Render) par l'URL Railway.
