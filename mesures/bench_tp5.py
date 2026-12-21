"""Mesurer filtre linéaire, arbre de prix et bisect pour le TP5."""

from __future__ import annotations

import argparse
import bisect
import csv
import random
import time
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mesures.outils_mesure import mediane_ms, sku_numero
from soukconnect.arbre_prix import ArbrePrix, filtrer_lineaire
from soukconnect.produit import Produit, ProduitEnStock

TAILLES = [1_000, 10_000, 100_000]
NB_REQUETES = 20
RESULTATS_ATTENDUS = 10
RACINE_PROJET = Path(__file__).resolve().parents[1]
DOSSIER_SORTIE = RACINE_PROJET / "docs" / "mesures"


def generer_produits(n: int, hasard: random.Random) -> list[ProduitEnStock]:
    produits = []
    for i in range(n):
        centimes = hasard.randint(1_000, 90_000)
        prix = Decimal(centimes) / 100
        produits.append(ProduitEnStock(sku_numero(i), f"Article {i}", prix, 1))
    return produits


def generer_intervalles(
    n: int, hasard: random.Random
) -> list[tuple[Decimal, Decimal]]:
    largeur = Decimal(890 * RESULTATS_ATTENDUS) / n
    return [
        (
            Decimal(bas := hasard.randint(1_000, 80_000)) / 100,
            Decimal(bas) / 100 + largeur,
        )
        for _ in range(NB_REQUETES)
    ]


def requetes_lineaires(
    produits: list[Produit], intervalles: list[tuple[Decimal, Decimal]]
) -> None:
    for bas, haut in intervalles:
        filtrer_lineaire(produits, bas, haut)


def requetes_arbre(arbre: ArbrePrix, intervalles: list[tuple[Decimal, Decimal]]) -> None:
    for bas, haut in intervalles:
        arbre.rechercher_intervalle(bas, haut)


def requetes_dichotomie(
    produits_tries: list[Produit],
    prix_tries: list[Decimal],
    intervalles: list[tuple[Decimal, Decimal]],
) -> list[Produit]:
    resultat: list[Produit] = []
    for bas, haut in intervalles:
        debut = bisect.bisect_left(prix_tries, bas)
        fin = bisect.bisect_right(prix_tries, haut)
        resultat = produits_tries[debut:fin]
    return resultat


def construire_arbre(produits: list[Produit]) -> ArbrePrix:
    arbre = ArbrePrix()
    for produit in produits:
        arbre.inserer(produit)
    return arbre


def par_requete(duree_ms: float) -> float:
    return round(duree_ms / NB_REQUETES, 5)


def mesurer_degenerescence() -> list[tuple[int, int, float]]:
    mesures = []
    for n in (1_000, 2_000, 4_000):
        produits = [
            ProduitEnStock(sku_numero(i), "Article", Decimal(i + 1), 1) for i in range(n)
        ]
        debut = time.perf_counter()
        arbre = construire_arbre(produits)
        duree_ms = (time.perf_counter() - debut) * 1000
        mesures.append((n, arbre.hauteur(), duree_ms))
    return mesures


def mesurer_taille(n: int) -> dict[str, int | float]:
    hasard = random.Random(n)
    produits = generer_produits(n, hasard)
    intervalles = generer_intervalles(n, hasard)

    debut = time.perf_counter()
    arbre = construire_arbre(produits)
    construction_ms = (time.perf_counter() - debut) * 1000

    produits_tries = sorted(produits, key=lambda produit: produit.prix)
    prix_tries = [produit.prix for produit in produits_tries]
    return {
        "n": n,
        "hauteur_arbre": arbre.hauteur(),
        "construction_arbre_ms": round(construction_ms, 1),
        "lineaire_ms": par_requete(mediane_ms(requetes_lineaires, produits, intervalles)),
        "arbre_ms": par_requete(mediane_ms(requetes_arbre, arbre, intervalles)),
        "dichotomie_ms": par_requete(
            mediane_ms(requetes_dichotomie, produits_tries, prix_tries, intervalles)
        ),
    }


def ecrire_resultats(resultats: list[dict[str, int | float]]) -> None:
    chemin = DOSSIER_SORTIE / "resultats_tp5.csv"
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        writer = csv.DictWriter(
            fichier,
            fieldnames=[
                "n",
                "hauteur_arbre",
                "construction_arbre_ms",
                "lineaire_ms",
                "arbre_ms",
                "dichotomie_ms",
            ],
        )
        writer.writeheader()
        writer.writerows(resultats)


def tracer_resultats(resultats: list[dict[str, int | float]]) -> None:
    tailles = [int(ligne["n"]) for ligne in resultats]
    fig, axe = plt.subplots(figsize=(8, 5))
    for cle, etiquette in (
        ("lineaire_ms", "Filtre linéaire O(n)"),
        ("arbre_ms", "Arbre binaire O(h + k)"),
        ("dichotomie_ms", "Liste triée + bisect O(log n + k)"),
    ):
        axe.plot(
            tailles, [float(ligne[cle]) for ligne in resultats], marker="o", label=etiquette
        )
    axe.set_xscale("log")
    axe.set_yscale("log")
    axe.set_xlabel("Nombre de produits n (échelle log)")
    axe.set_ylabel("Temps par requête, en ms (échelle log)")
    axe.set_title("Recherche des produits dans une fourchette de prix")
    axe.grid(True, which="both", alpha=0.3)
    axe.legend()
    fig.tight_layout()
    fig.savefig(DOSSIER_SORTIE / "courbe_tp5.png", dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grand", action="store_true", help="ajouter n = 1 000 000")
    arguments = parser.parse_args()

    tailles = TAILLES + ([1_000_000] if arguments.grand else [])
    resultats = []
    print(
        f"{'n':>9} | {'h':>4} | {'linéaire':>10} | "
        f"{'arbre':>9} | {'bisect':>9}   (ms/requête)"
    )
    for n in tailles:
        ligne = mesurer_taille(n)
        resultats.append(ligne)
        print(
            f"{n:>9} | {int(ligne['hauteur_arbre']):>4} | "
            f"{float(ligne['lineaire_ms']):>10.4f} | "
            f"{float(ligne['arbre_ms']):>9.4f} | "
            f"{float(ligne['dichotomie_ms']):>9.4f}"
        )

    DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)
    ecrire_resultats(resultats)
    tracer_resultats(resultats)

    print("\nArbre dégénéré (prix insérés dans l'ordre croissant) :")
    for n, hauteur, temps_ms in mesurer_degenerescence():
        print(f"  n = {n:>5} : hauteur {hauteur:>5}, construction en {temps_ms:8.1f} ms")


if __name__ == "__main__":
    main()
