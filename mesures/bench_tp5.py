"""Mesurer filtre linéaire, arbre de prix et bisect pour le TP5."""

from __future__ import annotations

import argparse
import csv
import random
from bisect import bisect_left, bisect_right
from collections.abc import Callable
from decimal import Decimal
from functools import partial
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mesures.outils_mesure import mediane_ms, sku_numero
from soukconnect.arbre_prix import ArbrePrix, filtrer_lineaire
from soukconnect.produit import Produit, ProduitEnStock

TAILLES = [1_000, 10_000, 100_000]
CENTIMES_MAX = 10_000_000
LARGEUR_INTERVALLE_CENTIMES = 500
NOMBRE_INTERVALLES = 20
RACINE_PROJET = Path(__file__).resolve().parents[1]
DOSSIER_SORTIE = RACINE_PROJET / "docs" / "mesures"


def generer_produits(n: int, graine: int = 2026) -> list[Produit]:
    hasard = random.Random(graine + n)
    return [
        ProduitEnStock(
            sku_numero(i),
            f"Article {i}",
            Decimal(hasard.randint(100, CENTIMES_MAX)).scaleb(-2),
            1,
        )
        for i in range(n)
    ]


def generer_intervalles(n: int) -> list[tuple[Decimal, Decimal]]:
    hasard = random.Random(50_000 + n)
    maximum = CENTIMES_MAX - LARGEUR_INTERVALLE_CENTIMES
    return [
        (
            Decimal(debut := hasard.randint(100, maximum)).scaleb(-2),
            Decimal(debut + LARGEUR_INTERVALLE_CENTIMES).scaleb(-2),
        )
        for _ in range(NOMBRE_INTERVALLES)
    ]


def rechercher_bisect(
    produits_tries: list[Produit],
    prix_tries: list[Decimal],
    prix_min: Decimal,
    prix_max: Decimal,
) -> list[Produit]:
    debut = bisect_left(prix_tries, prix_min)
    fin = bisect_right(prix_tries, prix_max)
    return produits_tries[debut:fin]


def executer_intervalles(
    recherche: Callable[[Decimal, Decimal], list[Produit]],
    intervalles: list[tuple[Decimal, Decimal]],
) -> None:
    for prix_min, prix_max in intervalles:
        recherche(prix_min, prix_max)


def mesurer_recherche(
    recherche: Callable[[Decimal, Decimal], list[Produit]],
    intervalles: list[tuple[Decimal, Decimal]],
) -> float:
    return mediane_ms(executer_intervalles, recherche, intervalles) / len(intervalles)


def construire_arbre_trie(n: int) -> ArbrePrix:
    arbre = ArbrePrix()
    for i in range(n):
        arbre.inserer(
            ProduitEnStock(
                sku_numero(i),
                f"Article {i}",
                Decimal(i + 1).scaleb(-2),
                1,
            )
        )
    return arbre


def mesurer_degenerescence() -> list[tuple[int, int, float]]:
    mesures = []
    for n in (1_000, 2_000, 4_000, 8_000):
        temps_ms = mediane_ms(construire_arbre_trie, n)
        hauteur = n
        mesures.append((n, hauteur, temps_ms))
    return mesures


def mesurer_taille(n: int) -> dict[str, int | float]:
    produits = generer_produits(n)
    arbre = ArbrePrix()
    for produit in produits:
        arbre.inserer(produit)

    produits_tries = sorted(produits, key=lambda produit: produit.prix)
    prix_tries = [produit.prix for produit in produits_tries]
    intervalles = generer_intervalles(n)

    lineaire = partial(filtrer_lineaire, produits)
    recherche_arbre = arbre.rechercher_intervalle
    recherche_bisect_partielle = partial(rechercher_bisect, produits_tries, prix_tries)
    return {
        "n": n,
        "hauteur": arbre.hauteur(),
        "lineaire_ms": mesurer_recherche(lineaire, intervalles),
        "arbre_ms": mesurer_recherche(recherche_arbre, intervalles),
        "bisect_ms": mesurer_recherche(recherche_bisect_partielle, intervalles),
    }


def ecrire_resultats(resultats: list[dict[str, int | float]]) -> None:
    chemin = DOSSIER_SORTIE / "resultats_tp5.csv"
    with chemin.open("w", newline="", encoding="utf-8") as fichier:
        writer = csv.DictWriter(
            fichier, fieldnames=["n", "hauteur", "lineaire_ms", "arbre_ms", "bisect_ms"]
        )
        writer.writeheader()
        writer.writerows(resultats)


def tracer_resultats(resultats: list[dict[str, int | float]]) -> None:
    tailles = [int(ligne["n"]) for ligne in resultats]
    fig, axe = plt.subplots(figsize=(8, 5))
    for cle, etiquette in (
        ("lineaire_ms", "Filtre linéaire"),
        ("arbre_ms", "Arbre binaire"),
        ("bisect_ms", "Liste triée + bisect"),
    ):
        axe.loglog(tailles, [float(ligne[cle]) for ligne in resultats], marker="o", label=etiquette)
    axe.set_xlabel("Nombre de produits (n)")
    axe.set_ylabel("Temps moyen par fourchette (ms)")
    axe.set_title("Recherche par intervalle de prix")
    axe.grid(True, which="both", linestyle=":")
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
        f"{'n':>10} | {'hauteur':>8} | {'linéaire ms':>12} | "
        f"{'arbre ms':>10} | {'bisect ms':>10}"
    )
    for n in tailles:
        ligne = mesurer_taille(n)
        resultats.append(ligne)
        print(
            f"{n:>10} | {int(ligne['hauteur']):>8} | "
            f"{float(ligne['lineaire_ms']):>12.6f} | "
            f"{float(ligne['arbre_ms']):>10.6f} | {float(ligne['bisect_ms']):>10.6f}"
        )

    DOSSIER_SORTIE.mkdir(parents=True, exist_ok=True)
    ecrire_resultats(resultats)
    tracer_resultats(resultats)

    print("\nConstruction d'un arbre dégénéré (prix déjà triés)")
    print(f"{'n':>10} | {'hauteur':>8} | {'construction ms':>16}")
    for n, hauteur, temps_ms in mesurer_degenerescence():
        print(f"{n:>10} | {hauteur:>8} | {temps_ms:>16.3f}")


if __name__ == "__main__":
    main()
