"""Le catalogue de la plateforme, indexé par référence (SKU)."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator

from soukconnect.exceptions import ErreurSoukConnect
from soukconnect.produit import Produit


class ProduitIntrouvable(ErreurSoukConnect):
    """Aucun produit ne porte cette référence."""


class Catalogue:
    def __init__(self) -> None:
        self._par_sku: dict[str, Produit] = {}
        self._par_cooperative: defaultdict[str, list[Produit]] = defaultdict(list)

    def ajouter(self, produit: Produit) -> None:
        if produit.sku in self._par_sku:
            raise ValueError(f"Le SKU {produit.sku} existe déjà")
        self._par_sku[produit.sku] = produit
        if produit.cooperative is not None:
            self._par_cooperative[produit.cooperative.nom].append(produit)

    def trouver(self, sku: str) -> Produit:
        try:
            return self._par_sku[sku]
        except KeyError:
            raise ProduitIntrouvable(f"Aucun produit de référence {sku}") from None

    def rechercher_lineaire(self, sku: str) -> Produit | None:
        for produit in self._par_sku.values():
            if produit.sku == sku:
                return produit
        return None

    def retirer(self, sku: str) -> Produit:
        produit = self.trouver(sku)
        del self._par_sku[sku]
        if produit.cooperative is not None:
            self._par_cooperative[produit.cooperative.nom].remove(produit)
        return produit

    def par_cooperative(self, nom: str) -> list[Produit]:
        return list(self._par_cooperative.get(nom, []))

    def __contains__(self, sku: object) -> bool:
        return sku in self._par_sku

    def __len__(self) -> int:
        return len(self._par_sku)

    def __iter__(self) -> Iterator[Produit]:
        return iter(self._par_sku.values())
