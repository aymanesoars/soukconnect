# Prédictions · TP4 (IA éteinte)

| Besoin de SoukConnect | Structure choisie | Opération dominante | Complexité prédite |
|---|---|---|---|
| Annuler la dernière modification du panier | Pile | Sommet : dépiler | O(1) |
| Préparer les commandes dans l'ordre d'arrivée | File / `deque` | Défiler | O(1) |
| Retrouver un produit par sa référence (SKU) | Table de hachage / `dict` | Recherche par clé | O(1) en moyenne |
| Retirer le premier élément d'une liste Python (`list.pop(0)`) | — | Décalage des éléments restants | O(n) |

Prédiction : si la recherche linéaire prend 1 unité pour 1 000 produits, elle prendra environ 100 unités pour 100 000.

## Mesures obtenues

| n | linéaire (ms) | index (ms) | pop(0) (ms) | popleft (ms) |
|---:|---:|---:|---:|---:|
| 1 000 | 0.09540 | 0.00024 | 0.14040 | 0.04800 |
| 10 000 | 0.85165 | 0.00030 | 199.45360 | 0.44950 |
| 100 000 | 7.66534 | 0.00042 | 15778.29280 | 10.18280 |

Quand `n` est multiplié par 10, la recherche linéaire augmente d'environ 10 fois. L'index reste presque constant.
`pop(0)` augmente fortement avec `n` et devient nettement plus lent que `deque.popleft()`. Un seul
`pop(0)` peut sembler rapide, mais répéter cette opération décale à chaque fois tous les éléments restants :
le coût total est quadratique.
