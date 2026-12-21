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
| 1 000 | 22 | 0.144110 | 0.002115 | 0.001395 |
| 10 000 | 31 | 0.987480 | 0.002420 | 0.001615 |
| 100 000 | 42 | 13.976655 | 0.003245 | 0.001245 |

![Courbe temps = f(n)](courbe_tp5.png)

## 3. Interprétation

1. Quand `n` est multiplié par 10, le filtre linéaire prend 6.85 puis 14.15 fois plus de temps ;
   sur 100 fois plus de produits, le temps augmente environ 97 fois, proche de la croissance en
   O(n). L'arbre aléatoire passe de 0.002115 à 0.003245 ms par fourchette (1.53 fois) et sa hauteur
   de 22 à 42. `bisect` passe de 0.001395 à 0.001245 ms ; cette légère baisse est du bruit de mesure,
   les durées étant très courtes.
2. Le coût fixe d'appel, le cache processeur, le ramasse-miettes et les comparaisons de `Decimal`
   expliquent les écarts entre les rapports mesurés et les complexités asymptotiques. La
   construction triée dégénérée prend 109.736, 446.257, 1751.152 et 7161.376 ms pour 1 000, 2 000,
   4 000 et 8 000 nœuds : chaque doublement approche un facteur quatre, comme prévu en O(n²).
3. Pour l'écran « produits entre 100 et 300 DH », une liste triée avec `bisect` est un choix simple
   pour un catalogue surtout consulté. L'arbre de recherche offre aussi une recherche efficace
   seulement si sa hauteur reste proche de O(log n) : l'arbre non équilibré de ce TP devient O(n)
   quand les prix sont insérés dans l'ordre.
