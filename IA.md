# TP6 - Tests et qualité

- Tests locaux : `157 passed`.
- Couverture de branches (`python -m pytest --cov`) : **94.33 %**, seuil minimal : 80 %.
- Contrôles de qualité effectués : normalisation ASCII des chiffres SKU, rejet des prix et poids
  non finis, validation stricte du type Decimal pour le poids.
- Le kata CodePromo est laissé au binôme : la consigne du TP demande de le réaliser sans IA.
- CI et paramètres partagés SonarQube sont préparés. Avant l'analyse Cloud, configurer le secret
  `SONAR_TOKEN` et les variables `SONAR_PROJECT_KEY` et `SONAR_ORGANIZATION` dans GitHub.
- Ajouter la capture du tableau de bord SonarQube après la première analyse authentifiée.

# TP7 - Travail collaboratif

- Story implémentée sur cette branche : US-33, recherche par mots-clés sans accents ni majuscules.
- Les quatre tests ajoutés reprennent les scénarios d'acceptation fournis dans le sujet. Le total
  passe de 157 à 161 tests : aucun test optionnel n'a été ajouté.
- Validation locale : 161 tests passés, couverture 92,87 %, Ruff lint et formatage réussis.
- L'IA a aidé à implémenter la story et à relire les changements; une revue humaine reste requise.
- Les membres du binôme, les relecteurs, la PR, la protection de `main`, la résolution de conflit
  et l'indicateur DORA restent à renseigner/réaliser avec l'équipe. Le Quality Gate SonarQube
  nécessite encore un projet connecté et ses paramètres GitHub.