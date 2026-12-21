# SoukConnect

Plateforme de démonstration mettant en relation les coopératives artisanales marocaines et leurs
clients. Le projet évolue par travaux pratiques du module M114.

## Mode de travail

Projet réalisé individuellement par `@aymanesoars`. Les modalités d'adaptation des étapes
collaboratives du TP7 (revue croisée, résolution de conflit et indicateur DORA) restent à confirmer
avec l'enseignant. Aucune revue par un pair n'est revendiquée.

## TP8 — choix de la pile

- **API :** FastAPI, en continuité avec le domaine Python des TP précédents.
- **Validation et contrat :** Pydantic et OpenAPI, disponible sur `/docs`.
- **Données :** dépôts en mémoire pour garder l'exercice centré sur les couches et les contrats.
- **Interface :** HTML, CSS et JavaScript sans framework, avec appels `fetch` à l'API versionnée.
- **Assistant :** recherche locale TF-IDF et réponse extractive par défaut. Un générateur Ollama
  peut être activé côté serveur; le navigateur ne communique jamais directement avec Ollama.

## Installer

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Lancer

```powershell
uvicorn soukconnect.api:app --reload
```

- Boutique : <http://127.0.0.1:8000/>
- Documentation interactive : <http://127.0.0.1:8000/docs>
- Tests et couverture : `python -m pytest --cov`
- Qualité : `ruff check .` puis `ruff format --check .`
- Évaluation de la recherche : `python -m mesures.evaluer_assistant`

La carte de test de démonstration est `4111 1111 1111 1111`. Les paiements sont simulés; aucun
paiement réel n'est envoyé à une banque.

## API REST (`/api/v1`)

Tous les montants de l'API sont exprimés en centimes de dirham (`14990` signifie `149,90 DH`).

| Méthode | Ressource | Succès | Erreurs principales |
|---|---|---:|---|
| GET | `/produits?q=&categorie=&prixMin=&prixMax=` | 200 | 422 |
| GET | `/produits/{sku}` | 200 | 404 |
| GET | `/categories` | 200 | |
| POST | `/paniers` | 201 | 422 |
| GET | `/paniers/{id}` | 200 | 404 |
| POST | `/paniers/{id}/lignes` | 200 | 404, 409, 422 |
| DELETE | `/paniers/{id}/lignes/{sku}` | 200 | 404 |
| POST | `/commandes` | 201 | 400, 402, 404, 409, 422 |
| GET | `/commandes/{numero}` | 200 | 403, 404 |
| POST | `/commandes/{numero}/expedition` | 200 | 404, 409 |
| DELETE | `/commandes/{numero}` | 204 | 404, 409 |
| POST | `/assistant/questions` | 200 | 422 |

## Architecture

```mermaid
flowchart LR
  web[web/ · HTML, CSS, JS] -->|fetch JSON| api[api.py · routes et DTO]
  api --> services[service_catalogue · service_commande]
  services --> domain[Domaine · catalogue, panier, commande, paiement]
  services --> repos[depots.py · dépôts en mémoire]
  api --> assistant[assistant.py · RAG local]
  assistant --> faq[(donnees/faq/*.md)]
```

Les routes valident et délèguent; elles ne portent pas les règles métier. Les DTO isolent le
contrat HTTP des objets du domaine. Les dépôts, la fabrique de paiement et la façade de commande
sont indépendants de FastAPI.

## Assistant

L'assistant découpe les documents Markdown par section, classe les passages par similarité TF-IDF,
écarte les instructions d'injection reconnues et cite les passages utilisés. Sous le seuil de
pertinence, il indique qu'il ne trouve pas la réponse. Le mode par défaut fonctionne hors ligne.

Le générateur Ollama est facultatif et s'active seulement sur le serveur :

```powershell
$env:SOUK_IA = "ollama"
$env:SOUK_MODELE = "qwen2.5:1.5b"
uvicorn soukconnect.api:app --reload
```

Sans serveur Ollama, la réponse extractive reste disponible. Le navigateur appelle uniquement
`/api/v1/assistant/questions`; il n'accède pas au service Ollama.

## Interface et données de démonstration

L'interface reprend les couleurs, la typographie, les espaces et les cartes du design Warm Atelier
fourni par Stitch. Elle est responsive et utilise des illustrations SVG locales. La recherche, les
filtres, le panier, le paiement simulé et l'assistant sont reliés à l'API; les données produits sont
fictives.

Les fichiers FAQ et le jeu d'évaluation fournis avec ce dépôt sont des données de démonstration
rédigées pour l'exercice. Les fichiers officiels mentionnés sur la page de cours n'étaient pas dans
les pièces jointes reçues; remplacez ces exemples par les fichiers du cours s'ils sont fournis.

## Limites connues

- Les paniers, commandes et stocks sont en mémoire et disparaissent au redémarrage.
- L'identité client est simulée; l'en-tête `X-Client-Email` n'est pas une authentification.
- Les paiements sont simulés et les données de carte ne sont jamais conservées.
- Le suivi transporteur, la politique de retour commune et les codes promo réels ne sont pas activés.
- Le Quality Gate SonarQube et les paramètres de projet doivent être vérifiés sur GitHub avant la
  livraison.