"""Codes promotionnels et politique de remise correspondante."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from soukconnect.exceptions import CodePromoInvalide
from soukconnect.outils import arrondir

_FORMAT_CODE = re.compile(r"[A-Z0-9]{3,}")


@dataclass(frozen=True)
class CodePromo:
    """Promotion en pourcentage, éventuellement limitée par une date et un panier minimum."""

    code: str
    pourcentage: int
    expire_le: date | None = None
    montant_minimum: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        code = self.code.strip().upper()
        if not _FORMAT_CODE.fullmatch(code):
            raise ValueError("Le code doit contenir au moins trois lettres ou chiffres.")
        if isinstance(self.pourcentage, bool) or not isinstance(self.pourcentage, int):
            raise ValueError("Le pourcentage doit être un entier entre 1 et 50.")
        if not 1 <= self.pourcentage <= 50:
            raise ValueError("Le pourcentage doit être compris entre 1 et 50.")
        if self.expire_le is not None and not isinstance(self.expire_le, date):
            raise ValueError("La date d'expiration doit être une date.")
        if not isinstance(self.montant_minimum, Decimal):
            raise ValueError("Le montant minimum doit être un Decimal.")
        if not self.montant_minimum.is_finite() or self.montant_minimum < 0:
            raise ValueError("Le montant minimum doit être positif et fini.")
        object.__setattr__(self, "code", code)

    def remise(self, montant: Decimal, aujourdhui: date) -> Decimal:
        """Calcule le montant de la remise, après validation des conditions du code."""
        if not isinstance(montant, Decimal) or not montant.is_finite() or montant < 0:
            raise ValueError("Le montant doit être un Decimal positif et fini.")
        if not isinstance(aujourdhui, date):
            raise ValueError("La date du jour doit être une date.")
        if self.expire_le is not None and aujourdhui > self.expire_le:
            raise CodePromoInvalide(f"Le code {self.code} a expiré.")
        if montant < self.montant_minimum:
            raise CodePromoInvalide(
                f"Le montant minimum pour le code {self.code} est de {self.montant_minimum} DH."
            )
        return arrondir(montant * Decimal(self.pourcentage) / Decimal("100"))


@dataclass(frozen=True)
class RemiseCodePromo:
    """Adapte un code promo à l'interface PolitiqueRemise utilisée par Commande."""

    code_promo: CodePromo
    aujourdhui: date

    def appliquer(self, montant: Decimal) -> Decimal:
        """Renvoie le sous-total après déduction de la remise promotionnelle."""
        reduction = self.code_promo.remise(montant, self.aujourdhui)
        return arrondir(montant - reduction)
