"""Factory qui crée le moyen de paiement demandé par l'API."""

from __future__ import annotations

from collections.abc import Callable

from soukconnect.paiement import (
    MoyenPaiement,
    PaiementCarte,
    PaiementLivraison,
    PaiementMobile,
    PaiementVirement,
    PasserelleBancaire,
)

Fabricant = Callable[[dict[str, str]], MoyenPaiement]


class MoyenPaiementFactory:
    def __init__(self, passerelle: PasserelleBancaire):
        self._fabricants: dict[str, Fabricant] = {
            "carte": lambda details: PaiementCarte(details.get("numero_carte", ""), passerelle),
            "virement": lambda _: PaiementVirement(),
            "livraison": lambda _: PaiementLivraison(),
            "mobile": lambda details: PaiementMobile(details.get("telephone", "")),
        }

    def enregistrer(self, code: str, fabricant: Fabricant) -> None:
        """Ajoute un moyen de paiement sans modifier l'API."""
        self._fabricants[code] = fabricant

    def creer(self, code: str, details: dict[str, str]) -> MoyenPaiement:
        try:
            fabricant = self._fabricants[code]
        except KeyError:
            raise ValueError(f"Moyen de paiement inconnu : {code}") from None
        return fabricant(details)

    def codes(self) -> list[str]:
        return sorted(self._fabricants)
