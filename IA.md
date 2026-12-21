# TP6 - Tests et qualité

- Tests locaux : `157 passed`.
- Couverture de branches (`python -m pytest --cov`) : **94.33 %**, seuil minimal : 80 %.
- Contrôles de qualité effectués : normalisation ASCII des chiffres SKU, rejet des prix et poids
  non finis, validation stricte du type Decimal pour le poids.
- Le kata CodePromo est laissé au binôme : la consigne du TP demande de le réaliser sans IA.
- CI et paramètres partagés SonarQube sont préparés. Avant l'analyse Cloud, configurer le secret
  `SONAR_TOKEN` et les variables `SONAR_PROJECT_KEY` et `SONAR_ORGANIZATION` dans GitHub.
- Ajouter la capture du tableau de bord SonarQube après la première analyse authentifiée.