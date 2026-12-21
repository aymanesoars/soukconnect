"""Recherche de produits par mots-clés avec un index inversé."""

from soukconnect.outils import mots_normalises, sans_accents
from soukconnect.produit import Produit

_MOTS_VIDES = frozenset({"de", "la"})


class IndexTexte:
    """Indexe les noms de produits et recherche ceux qui contiennent tous les mots."""

    def __init__(self) -> None:
        self._produits: dict[str, Produit] = {}
        self._index: dict[str, set[str]] = {}
        self._mots_par_sku: dict[str, set[str]] = {}

    def indexer(self, produit: Produit) -> None:
        sku = produit.sku
        anciens_mots = self._mots_par_sku.pop(sku, set())
        for mot in anciens_mots:
            skus = self._index[mot]
            skus.discard(sku)
            if not skus:
                del self._index[mot]

        mots = set(mots_normalises(produit.nom)) - _MOTS_VIDES
        self._produits[sku] = produit
        self._mots_par_sku[sku] = mots
        for mot in mots:
            self._index.setdefault(mot, set()).add(sku)

    def rechercher(self, requete: str) -> list[Produit]:
        mots = set(mots_normalises(requete)) - _MOTS_VIDES
        if not mots:
            return []

        correspondances: set[str] | None = None
        for mot in mots:
            skus = self._index.get(mot, set())
            correspondances = skus.copy() if correspondances is None else correspondances & skus
            if not correspondances:
                return []

        return sorted(
            (self._produits[sku] for sku in correspondances),
            key=lambda produit: (sans_accents(produit.nom).casefold(), produit.sku),
        )
