"""Arbre binaire de recherche (ABR) des produits, ordonné par prix."""

from __future__ import annotations

from collections import deque
from decimal import Decimal

from soukconnect.produit import Produit


class _Noeud:
    __slots__ = ("droite", "gauche", "prix", "produits")

    def __init__(self, produit: Produit):
        self.prix = produit.prix
        self.produits = [produit]
        self.gauche: _Noeud | None = None
        self.droite: _Noeud | None = None


class ArbrePrix:
    """Insertion et recherche en O(h), avec h la hauteur de l'arbre."""

    def __init__(self) -> None:
        self._racine: _Noeud | None = None
        self._taille = 0

    def inserer(self, produit: Produit) -> None:
        """Insertion itérative, également sûre pour un arbre dégénéré."""
        self._taille += 1
        if self._racine is None:
            self._racine = _Noeud(produit)
            return
        noeud = self._racine
        while True:
            if produit.prix == noeud.prix:
                noeud.produits.append(produit)
                return
            if produit.prix < noeud.prix:
                if noeud.gauche is None:
                    noeud.gauche = _Noeud(produit)
                    return
                noeud = noeud.gauche
            else:
                if noeud.droite is None:
                    noeud.droite = _Noeud(produit)
                    return
                noeud = noeud.droite

    def rechercher_intervalle(self, prix_min: Decimal, prix_max: Decimal) -> list[Produit]:
        """Produits de prix [prix_min, prix_max], triés : O(h + k)."""
        if prix_min > prix_max:
            return []
        resultat: list[Produit] = []
        pile: list[_Noeud] = []
        noeud = self._racine
        while pile or noeud is not None:
            while noeud is not None:
                if noeud.prix >= prix_min:
                    pile.append(noeud)
                    noeud = noeud.gauche
                else:
                    noeud = noeud.droite
            if not pile:
                break
            noeud = pile.pop()
            if noeud.prix > prix_max:
                break
            resultat.extend(noeud.produits)
            noeud = noeud.droite
        return resultat

    def minimum(self) -> Decimal | None:
        """Le plus petit prix, ou None si l'arbre est vide."""
        noeud = self._racine
        if noeud is None:
            return None
        while noeud.gauche is not None:
            noeud = noeud.gauche
        return noeud.prix

    def maximum(self) -> Decimal | None:
        """Le plus grand prix, ou None si l'arbre est vide."""
        noeud = self._racine
        if noeud is None:
            return None
        while noeud.droite is not None:
            noeud = noeud.droite
        return noeud.prix

    def hauteur(self) -> int:
        """Nombre de niveaux (0 si vide), sans récursion."""
        if self._racine is None:
            return 0
        hauteur = 0
        file = deque([(self._racine, 1)])
        while file:
            noeud, niveau = file.popleft()
            hauteur = max(hauteur, niveau)
            if noeud.gauche is not None:
                file.append((noeud.gauche, niveau + 1))
            if noeud.droite is not None:
                file.append((noeud.droite, niveau + 1))
        return hauteur

    def __len__(self) -> int:
        return self._taille


def filtrer_lineaire(
    produits: list[Produit], prix_min: Decimal, prix_max: Decimal
) -> list[Produit]:
    """Version naïve : tout parcourir, garder les produits, puis les trier."""
    trouves = [produit for produit in produits if prix_min <= produit.prix <= prix_max]
    return sorted(trouves, key=lambda produit: produit.prix)
