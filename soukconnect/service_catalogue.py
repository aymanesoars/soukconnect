"""Recherche catalogue combinant prix, catégories et mots-clés."""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal

from soukconnect.arbre_prix import ArbrePrix
from soukconnect.catalogue import Catalogue
from soukconnect.categories import Categorie
from soukconnect.produit import Produit
from soukconnect.recherche import IndexTexte


class ServiceCatalogue:
    def __init__(self, catalogue: Catalogue, categories: Categorie):
        self.catalogue = catalogue
        self.categories = categories
        self._arbre = ArbrePrix()
        self._index = IndexTexte()
        self._categorie_de: dict[str, str] = {}
        for produit in catalogue:
            self._arbre.inserer(produit)
            self._index.indexer(produit)
        for categorie_nom, produits in self._produits_par_categorie(categories):
            for produit in produits:
                self._categorie_de[produit.sku] = categorie_nom

    @staticmethod
    def _produits_par_categorie(racine: Categorie) -> Iterator[tuple[str, tuple[Produit, ...]]]:
        file = [racine]
        while file:
            noeud = file.pop()
            yield noeud.nom, noeud.produits
            file.extend(noeud.enfants)

    def categorie_de(self, produit: Produit) -> str | None:
        return self._categorie_de.get(produit.sku)

    def rechercher(
        self,
        texte: str | None = None,
        categorie: str | None = None,
        prix_min: Decimal | None = None,
        prix_max: Decimal | None = None,
    ) -> list[Produit]:
        """Combine les filtres et renvoie les produits par prix croissant."""
        if prix_min is not None or prix_max is not None:
            bas = prix_min if prix_min is not None else Decimal("0")
            haut = prix_max if prix_max is not None else Decimal("1e9")
            produits = self._arbre.rechercher_intervalle(bas, haut)
        else:
            produits = sorted(self.catalogue, key=lambda produit: produit.prix)
        if categorie:
            noeud = self.categories.trouver(categorie)
            autorises = {p.sku for p in noeud.tous_les_produits()} if noeud else set()
            produits = [produit for produit in produits if produit.sku in autorises]
        if texte:
            trouves = {produit.sku for produit in self._index.rechercher(texte)}
            produits = [produit for produit in produits if produit.sku in trouves]
        return produits
