# SoukConnect

Plateforme de démonstration pour les coopératives d'artisans marocains, réalisée dans le cadre
du module M114 — Développement web et génie logiciel.

## Travail individuel

Ce dépôt est réalisé individuellement par `@aymanesoars`. L'adaptation des activités de binôme
et de revue croisée du TP7 reste à confirmer avec l'enseignant. Aucune revue par un binôme
n'est revendiquée ici.

## Installation (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Vérifications

```powershell
python -m pytest --cov
ruff check .
ruff format --check .
```

## Organisation

- `soukconnect/` : domaine et logique de l'application.
- `tests/` : tests automatisés avec pytest.
- `web/` : interface web.
- `mesures/` : scripts de mesure des TP4 et TP5.
- `docs/` : documentation de conception et rapports de mesure.
- `IA.md` : journal d'utilisation de l'IA et éléments à vérifier.

## État de la branche

La branche courante est consacrée au TP6. Le commit TP6 versionné a été validé à 157 tests et
94,33 % de couverture. Le kata CodePromo reste à réaliser sans IA, comme le demande le sujet.
La Quality Gate SonarQube n'est pas encore vérifiée; le workflow peut passer sans lancer
l'analyse si les paramètres Sonar ne sont pas configurés dans GitHub.
