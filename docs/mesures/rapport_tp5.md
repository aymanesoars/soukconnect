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
présente la médiane de cinq séries, exprimée en ms par fourchette. Le CSV inclut aussi le temps de
construction de l'arbre aléatoire.
Les résultats exacts sont enregistrés dans [resultats_tp5.csv](resultats_tp5.csv).

| n | hauteur de l'arbre | linéaire (ms) | arbre (ms) | bisect (ms) |
|---:|---:|---:|---:|---:|
| 1 000 | 23 | 0.09523 | 0.00322 | 0.00098 |
| 10 000 | 30 | 1.03201 | 0.00589 | 0.00089 |
| 100 000 | 39 | 8.35564 | 0.00243 | 0.00093 |

![Courbe temps = f(n)](courbe_tp5.png)

## 3. Interprétation

1. Quand `n` est multiplié par 10, le filtre linéaire prend 10.84 puis 8.10 fois plus de temps ;
   sur 100 fois plus de produits, le temps augmente environ 87.7 fois, proche de la croissance en
   O(n). L'arbre aléatoire a une hauteur de 23, 30 puis 39 ; les temps de recherche restent de
   quelques microsecondes par fourchette. `bisect` reste autour de 0.001 ms.
2. Le coût fixe d'appel, le cache processeur, le ramasse-miettes et les comparaisons de `Decimal`
   expliquent les écarts entre les rapports mesurés et les complexités asymptotiques. La
   construction triée dégénérée prend 58.4, 230.0 et 980.4 ms pour 1 000, 2 000 et 4 000 nœuds :
   chaque doublement approche un facteur quatre, comme prévu en O(n²).
3. Pour l'écran « produits entre 100 et 300 DH », une liste triée avec `bisect` est un choix simple
   pour un catalogue surtout consulté. L'arbre de recherche offre aussi une recherche efficace
   seulement si sa hauteur reste proche de O(log n) : l'arbre non équilibré de ce TP devient O(n)
   quand les prix sont insérés dans l'ordre.
