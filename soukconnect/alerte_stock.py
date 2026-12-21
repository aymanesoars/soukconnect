"""Alertes de stock bas émises après le paiement d'une commande."""

from dataclasses import dataclass

from soukconnect.commande import Commande
from soukconnect.produit import ProduitEnStock


@dataclass(frozen=True)
class Alerte:
    cooperative: str
    sku: str
    stock_restant: int


class AlerteStock:
    def __init__(self, seuil: int = 5):
        if isinstance(seuil, bool) or not isinstance(seuil, int) or seuil < 0:
            raise ValueError("Le seuil doit être un entier positif ou nul")
        self.seuil = seuil
        self.alertes: list[Alerte] = []

    def sur_commande_payee(self, commande: Commande) -> None:
        for ligne in commande.lignes:
            produit = ligne.produit
            if not isinstance(produit, ProduitEnStock) or produit.cooperative is None:
                continue
            stock_avant_commande = produit.stock + ligne.quantite
            if stock_avant_commande >= self.seuil > produit.stock:
                self.alertes.append(Alerte(produit.cooperative.nom, produit.sku, produit.stock))
