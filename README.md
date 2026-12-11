# VisualizeData

> Transformez vos données en décisions stratégiques.

## Structure du repo

```
visualizedata-assistant/
├── app/                    ← Assistant IA Streamlit (Render Web Service)
│   ├── app.py
│   ├── requirements.txt
│   ├── .python-version
│   └── .streamlit/
│       └── config.toml     ← thème VisualizeData (charte 2026)
├── site/                   ← Site vitrine HTML (Render Static Site)
│   └── index.html          ← site complet + assistant intégré en iframe
├── render.yaml
├── .gitignore
└── README.md
```

## Version 2 de l'assistant — ce qui change

**Design (identité VisualizeData)**
- Typographie Sora / Manrope, indigo `#4F46E5` en accent principal, orange `#F97316` réservé aux insights, fonds `#EEF4FF`.
- Thème Plotly `visualizedata` appliqué à tous les graphiques (indigo en série principale, orange en second).
- Grille modulaire : bandeau de métriques en cellules séparées, colonnes contrôles / graphique.
- Écran d'accueil repensé : zone d'import, quatre fonctionnalités, bloc « exemple de sortie ».
- Thème Streamlit natif dans `.streamlit/config.toml` (couleurs, fond, texte) — l'application et le site partagent la même identité.
- Le CSS et les blocs HTML sont injectés avec `st.html()` et non `st.markdown(unsafe_allow_html=True)` : Streamlit interrompait le bloc HTML à la première ligne vide, ce qui affichait la feuille de style en texte brut dans la page.

**Analyse**
- Détection automatique des colonnes de dates (`coerce_dates`).
- Constats automatiques : variable la plus incomplète, doublons, valeurs extrêmes (IQR), corrélation la plus forte, période couverte.
- Onglet Qualité : complétude par variable en barres, table des valeurs extrêmes.
- Onglet Statistiques : corrélations principales + matrice de corrélation.
- Onglet Visualisations : histogramme (classes réglables, découpage), nuage de points (tendance OLS), boîte à moustaches, série temporelle avec granularité et agrégation.
- Choix de la feuille pour les classeurs Excel multi-feuilles.
- Lecture CSV plus robuste (utf-8, utf-8-sig, latin-1) et mise en cache (`st.cache_data`).

**Assistant IA**
- Conversation suivie : historique en `st.session_state`, `st.chat_input`, réponse en streaming.
- Questions suggérées en un clic.
- Contexte enrichi envoyé au modèle : corrélations, valeurs extrêmes, doublons, plages de dates.
- Prompt système orienté décision : constat → chiffre → implication → une recommandation.
- Rappel explicite : seul un résumé statistique et un échantillon de 12 lignes sont transmis.

**Export**
- Rapport Markdown téléchargeable (vue d'ensemble, constats, qualité, statistiques, échanges IA).
- Export CSV du jeu de données dédoublonné.

## Identité de marque (charte 2026, validée le 11/12/2026)

| Rôle | Couleur |
| --- | --- |
| Encre — titres, fonds sombres | `#10233F` |
| Orange Abidjan — l'accent, un seul par visuel | `#E8661A` (texte et boutons en `#B84A0C` pour le contraste) |
| Lagune — hausses, résultats positifs | `#1F8A70` |
| Givre — fonds clairs | `#F3F5F8` |
| Texte courant | `#3E4C63` |

Typographie : **Space Grotesk** pour les titres et chiffres clés, **Inter** pour le texte. Symbole : trois barres montantes, la dernière orange. Signature : *Des données aux décisions.* Les jetons sont en tête de `app/app.py` et dans `site/styles.css`.

## Site vitrine — version 2

- Positionnement « partenaire Data & AI pour la décision » : chaîne de valeur Données → Analyse → Visualisation → Insight → Décision → Performance, problèmes traités, 7 services, méthode en 7 étapes, technologies, secteurs.
- L'assistant IA est présenté comme **Projet 01** de VisualizeData (FormaPro en Projet 02), et non comme le produit principal.
- La section `#assistant` présente le projet (parcours en 4 étapes + aperçu de l'écran d'analyse) et **ouvre l'application web dans un nouvel onglet** — pas d'iframe.
- Remplacez l'URL `https://visualizedata-assistant.onrender.com` par l'URL Render réelle : elle apparaît dans le bouton de la barre de navigation et dans les deux liens de la section Assistant.
- Le logo est un V construit en SVG inline (marine + indigo, point orange) : lisible en favicon et en noir et blanc. À remplacer par le logo final quand il sera dessiné.

## Moteur d'analyse — alternatives à OpenAI

L'onglet Assistant IA fonctionne **sans aucune clé** : le moteur « Analyse locale » rédige la réponse à partir des statistiques calculées sur place (aucune donnée ne quitte l'application). Pour une lecture rédigée, ajoutez la clé d'un fournisseur dans Render → Environment ; le moteur apparaît alors dans la barre latérale.

| Fournisseur | Variable | Modèle par défaut | Remarque |
| --- | --- | --- | --- |
| OpenAI | `OPENAI_API_KEY` | gpt-4o-mini | Le plus complet, payant à l'usage |
| Groq | `GROQ_API_KEY` | llama-3.3-70b-versatile | Palier gratuit généreux, très rapide |
| Mistral | `MISTRAL_API_KEY` | mistral-small-latest | Hébergement européen, bon français |
| Google Gemini | `GEMINI_API_KEY` | gemini-2.0-flash | Palier gratuit |
| OpenRouter | `OPENROUTER_API_KEY` | llama-3.3-70b-instruct | Un compte, plusieurs modèles |

Tous passent par la même bibliothèque `openai` (API compatible) : aucune dépendance supplémentaire.

## Connexion Google (non active)

Le code actuel **n'impose aucune connexion** : `st.login()` n'est pas appelé et `Authlib` n'est pas dans `requirements.txt`. Les étapes de mise en place sont décrites dans `GOOGLE-AUTH.md` si vous décidez de fermer l'application.

## Déploiement sur Render

```bash
git add .
git commit -m "feat: assistant v2 — design Modernist + analyses enrichies"
git push origin main
```

- Render → New → Blueprint → sélectionner ce repo (`render.yaml` crée les 2 services).
- Dans Render > visualizedata-assistant > Environment : `OPENAI_API_KEY` = votre clé (jamais dans le code).
- `OPENAI_MODEL` est déjà défini sur `gpt-4o-mini` ; changez-le pour un autre modèle si besoin.
- Une fois l'assistant déployé, remplacez `https://visualizedata-assistant.onrender.com` dans `site/index.html` par votre vraie URL.

## Lancer localement

```bash
cd app
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
streamlit run app.py
```

## Tests

```bash
pip install -r app/requirements.txt pytest
pytest -q
```

Les tests (`tests/`) parcourent les cinq modules avec les jeux d'exemple : audit, analyses, graphiques et prédiction, chat IA (analyse locale et fournisseur simulé par un faux serveur local, sans clé ni réseau) et rapport. Ils tournent aussi sur GitHub à chaque PR.

## Stack
- Python · Streamlit · Pandas · Plotly · statsmodels · OpenAI API
- Site vitrine : HTML/CSS vanilla
- Hébergement : Render (Static Site + Web Service)
