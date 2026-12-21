# TP6 - Tests et qualité

- Tests locaux : `157 passed`.
- Couverture de branches (`python -m pytest --cov`) : **94.33 %**, seuil minimal : 80 %.
- Contrôles de qualité effectués : normalisation ASCII des chiffres SKU, rejet des prix et poids
  non finis, validation stricte du type Decimal pour le poids.
- Le kata CodePromo reste à réaliser sans IA, comme l'exige la consigne. Le travail est individuel;
  demander à l'enseignant comment adapter les étapes de binôme et les revues croisées du TP7.
- CI et paramètres partagés SonarQube sont préparés. Avant l'analyse Cloud, configurer le secret
  `SONAR_TOKEN` et les variables `SONAR_PROJECT_KEY` et `SONAR_ORGANIZATION` dans GitHub.
- Ajouter la capture du tableau de bord SonarQube après la première analyse authentifiée.

# TP7 - Travail collaboratif

- Story implémentée sur cette branche : US-33, recherche par mots-clés sans accents ni majuscules.
- Les quatre tests ajoutés reprennent les scénarios d'acceptation fournis dans le sujet. Le total
  passe de 157 à 161 tests : aucun test optionnel n'a été ajouté.
- Validation locale : 161 tests passés, couverture 92,87 %, Ruff lint et formatage réussis.
- Travail individuel : cette livraison ne couvre que US-33; les cinq autres stories TP7 ne sont
  pas revendiquées comme réalisées.
- L'IA a aidé à implémenter la story et à relire les changements; aucune revue par un pair n'est
  revendiquée. Demander à l'enseignant comment adapter les exigences de revue, conflit et DORA.
- La PR, la protection de `main` et le Quality Gate SonarQube restent à traiter; ce dernier
  nécessite un projet connecté et ses paramètres GitHub.

# TP8 - API, interface et assistant

- La branche TP8 est basée sur la branche TP7 `feature/us-33-recherche`, car `main` n'intègre pas
  encore les prérequis TP6/TP7.
- L'IA a aidé à implémenter les dépôts, services, DTO, routes, tests d'intégration et l'assistant
  RAG. La revue humaine et la Quality Gate distante restent à faire.
- Ollama est facultatif côté serveur (`SOUK_IA=ollama`); l'interface Stitch appelle uniquement
  l'API SoukConnect et ne se connecte pas à Ollama.
- Les écrans reprennent le système visuel Warm Atelier de l'archive Stitch fournie; les illustrations
  de produits sont des SVG locaux.
- Les documents FAQ et le jeu d'évaluation officiels indiqués par le sujet n'étaient pas joints.
  Les données actuellement dans `donnees/` sont des exemples de démonstration à remplacer si le
  Product Owner fournit les documents du cours.
- Validation locale : 190 tests passés, couverture 94,73 %, Ruff lint/formatage réussis, contrôle
  syntaxique JavaScript réussi et navigation/recherche/panier/assistant vérifiés dans le navigateur.
- L'évaluation du jeu local de 14 questions donne hit@1 = 100 % et hit@3 = 100 %. Ce jeu est un
  exemple rédigé ici, pas le fichier officiel du cours. Le total de 190 tests ne comprend pas les
  scénarios des cinq autres stories TP7; les 206 tests de référence du TP8 supposent les six stories.
- Données et paiements de démonstration uniquement : dépôts en mémoire, identité non authentifiée,
  carte simulée, suivi transporteur et politique de retour non implémentés.