# Prédictions · TP4 (IA éteinte)

| Besoin de SoukConnect | Structure choisie | Opération dominante | Complexité prédite |
|---|---|---|---|
| Annuler la dernière modification du panier | Pile | Sommet : dépiler | O(1) |
| Préparer les commandes dans l'ordre d'arrivée | File / `deque` | Défiler | O(1) |
| Retrouver un produit par sa référence (SKU) | Table de hachage / `dict` | Recherche par clé | O(1) en moyenne |
| Retirer le premier élément d'une liste Python (`list.pop(0)`) | — | Décalage des éléments restants | O(n) |

Prédiction : si la recherche linéaire prend 1 unité pour 1 000 produits, elle prendra environ 100 unités pour 100 000.
