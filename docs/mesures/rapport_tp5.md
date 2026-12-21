# Rapport de mesures · TP5

Binôme : — · Date : 2026-12-21 · Machine : Intel Core i5-11400H, 32 Go RAM, Python 3.12.10

## 1. Prédictions

| Opération | Complexité prédite | Temps prédit pour n = 100 000 si n = 1 000 prend 1 unité |
|---|---|---|
| Filtre linéaire d'une fourchette de prix | O(n) | 100 unités |
| Recherche dans l'arbre binaire (prix aléatoires) | O(h + k), h ≈ O(log n) | environ 2 unités si k reste petit |
| Liste triée + bisect | O(log n + k) | environ 2 unités si k reste petit |
| Construction de l'arbre avec des prix déjà triés | O(n²) | doubler n multiplie le temps par environ 4 |

## 2. Mesures

Les valeurs sont générées avec une graine fixe. Chaque série mesure 20 fourchettes ; le tableau
présente la médiane de cinq séries, exprimée en ms par fourchette.
Les résultats exacts sont enregistrés dans [resultats_tp5.csv](resultats_tp5.csv).

| n | hauteur de l'arbre | linéaire (ms) | arbre (ms) | bisect (ms) |
|---:|---:|---:|---:|---:|
| 1 000 | 22 | 0.128200 | 0.001485 | 0.000945 |
| 10 000 | 31 | 1.542120 | 0.003040 | 0.002650 |
| 100 000 | 42 | 16.119925 | 0.003450 | 0.001875 |

![Courbe temps = f(n)](courbe_tp5.png)

## 3. Interprétation

1. Quand `n` est multiplié par 10, le filtre linéaire prend respectivement 12.0 puis 10.45 fois plus
   de temps (125.7 fois entre 1 000 et 100 000), proche de sa croissance en O(n). L'arbre aléatoire
   passe de 0.001485 à 0.003450 ms par fourchette sur 100 fois plus de produits (2.32 fois) ; sa
   hauteur ne passe que de 22 à 42. `bisect` passe de 0.000945 à 0.001875 ms (1.98 fois).
2. À ces petits temps, le coût fixe d'appel, le cache processeur, le ramasse-miettes et les
   comparaisons de `Decimal` rendent les rapports bruités ; le résultat par arbre ou bisect peut
   donc varier légèrement sans contredire leur complexité asymptotique. La construction triée
   dégénérée prend 139.222, 450.579, 1667.699 et 7016.722 ms pour 1 000, 2 000, 4 000 et 8 000
   nœuds : chaque doublement approche un facteur quatre, comme prévu en O(n²).
3. Pour l'écran « produits entre 100 et 300 DH », une liste triée avec `bisect` est un choix simple
   pour un catalogue surtout consulté. L'arbre de recherche offre aussi une recherche efficace
   seulement si sa hauteur reste proche de O(log n) : l'arbre non équilibré de ce TP devient O(n)
   quand les prix sont insérés dans l'ordre.
