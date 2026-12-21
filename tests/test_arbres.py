import random
from decimal import Decimal

import pytest

from soukconnect.arbre_prix import ArbrePrix, filtrer_lineaire
from soukconnect.categories import Categorie
from soukconnect.produit import ProduitEnStock, ProduitNumerique


def creer_produit(i: int, prix: int) -> ProduitEnStock:
    return ProduitEnStock(f"TST-{i:04d}", f"Produit {i}", Decimal(prix), 1)


def arbre_categories() -> Categorie:
    catalogue = Categorie("Catalogue")
    terroir = catalogue.ajouter_sous_categorie("Terroir")
    terroir.ajouter_produit(creer_produit(6, 600))
    argan = terroir.ajouter_sous_categorie("Argan")
    huiles = argan.ajouter_sous_categorie("Huiles")
    amlou = argan.ajouter_sous_categorie("Amlou")
    decoration = catalogue.ajouter_sous_categorie("Décoration")
    poterie = decoration.ajouter_sous_categorie("Poterie")
    ateliers = catalogue.ajouter_sous_categorie("Ateliers en ligne")
    huiles.ajouter_produit(creer_produit(1, 100))
    huiles.ajouter_produit(creer_produit(2, 200))
    amlou.ajouter_produit(creer_produit(3, 300))
    poterie.ajouter_produit(creer_produit(4, 400))
    ateliers.ajouter_produit(creer_produit(5, 500))
    return catalogue


def test_fixture_tp5_avec_produit_numerique_et_stock():
    racine = Categorie("Catalogue")
    terroir = racine.ajouter_sous_categorie("Terroir")
    argan = terroir.ajouter_sous_categorie("Argan")
    huiles = argan.ajouter_sous_categorie("Huiles")
    amlou = argan.ajouter_sous_categorie("Amlou")
    poterie = racine.ajouter_sous_categorie("Décoration").ajouter_sous_categorie("Poterie")
    ateliers = racine.ajouter_sous_categorie("Ateliers en ligne")

    huiles.ajouter_produit(ProduitEnStock("ARG-250", "Huile", Decimal("149.90"), 10))
    huiles.ajouter_produit(ProduitEnStock("ARG-500", "Huile", Decimal("269.00"), 4))
    amlou.ajouter_produit(ProduitEnStock("ARG-310", "Amlou", Decimal("89.00"), 12))
    terroir.ajouter_produit(ProduitEnStock("MIE-01", "Miel", Decimal("180.00"), 3))
    poterie.ajouter_produit(ProduitEnStock("POT-12", "Poterie", Decimal("220.00"), 5))
    ateliers.ajouter_produit(ProduitNumerique("ATL-01", "Atelier tissage", Decimal("150")))

    assert racine.nombre_produits() == 6
    assert argan.nombre_produits() == 3
    assert argan.valeur_stock() == Decimal("3643.00")
    assert ateliers.valeur_stock() == Decimal("0")
    assert "      Huiles (2)" in racine.afficher()


def test_categorie_exige_un_nom():
    with pytest.raises(ValueError):
        Categorie("  ")


def test_ajouter_sous_categorie_garde_le_parent():
    parent = Categorie("Terroir")
    enfant = parent.ajouter_sous_categorie("Argan")
    assert enfant.parent is parent
    assert parent.enfants == (enfant,)


def test_doublon_de_sous_categorie_est_refuse():
    parent = Categorie("Terroir")
    parent.ajouter_sous_categorie("Argan")
    with pytest.raises(ValueError):
        parent.ajouter_sous_categorie("Argan")


def test_nombre_produits_inclut_tous_les_descendants():
    racine = arbre_categories()
    assert racine.nombre_produits() == 6
    assert racine.trouver("Terroir").nombre_produits() == 4


def test_chemin_et_profondeur():
    huiles = arbre_categories().trouver("Huiles")
    assert huiles.chemin() == "Catalogue › Terroir › Argan › Huiles"
    assert huiles.profondeur() == 3


def test_valeur_stock_est_aggregatee_recursivement():
    assert arbre_categories().valeur_stock() == Decimal("2100")


def test_tous_les_produits_est_un_parcours_prefixe():
    produits = arbre_categories().tous_les_produits()
    assert [produit.sku for produit in produits] == [
        "TST-0006",
        "TST-0001",
        "TST-0002",
        "TST-0003",
        "TST-0004",
        "TST-0005",
    ]


def test_trouver_retourne_le_premier_noeud_correspondant():
    racine = arbre_categories()
    assert racine.trouver("Argan").chemin() == "Catalogue › Terroir › Argan"
    assert racine.trouver("Absent") is None


def test_hauteur_d_une_feuille_est_zero():
    assert Categorie("Feuille").hauteur() == 0


def test_hauteur_de_l_arbre_de_categories():
    assert arbre_categories().hauteur() == 3


def test_parcours_largeur_visite_niveau_par_niveau():
    assert arbre_categories().parcours_largeur() == [
        "Catalogue",
        "Terroir",
        "Décoration",
        "Ateliers en ligne",
        "Argan",
        "Poterie",
        "Huiles",
        "Amlou",
    ]


def test_affichage_indent_et_compte_les_produits():
    lignes = arbre_categories().afficher().splitlines()
    assert lignes[0] == "Catalogue (6)"
    assert lignes[1] == "  Terroir (4)"
    assert lignes[2] == "    Argan (3)"


def test_arbre_prix_vide():
    arbre = ArbrePrix()
    assert len(arbre) == 0
    assert arbre.minimum() is None
    assert arbre.maximum() is None
    assert arbre.hauteur() == 0
    assert arbre.rechercher_intervalle(Decimal("1"), Decimal("10")) == []


def test_insertion_et_extremes():
    arbre = ArbrePrix()
    for i, prix in enumerate([220, 89, 1200, 149, 300]):
        arbre.inserer(creer_produit(i, prix))
    assert len(arbre) == 5
    assert arbre.minimum() == Decimal("89")
    assert arbre.maximum() == Decimal("1200")
    assert arbre.hauteur() == 3


def test_recherche_intervalle_est_inclusive_et_triee():
    arbre = ArbrePrix()
    produits = [creer_produit(i, prix) for i, prix in enumerate([220, 89, 1200, 149, 300])]
    for produit in produits:
        arbre.inserer(produit)
    resultat = arbre.rechercher_intervalle(Decimal("149"), Decimal("300"))
    assert [produit.prix for produit in resultat] == [
        Decimal("149"),
        Decimal("220"),
        Decimal("300"),
    ]


def test_prix_identiques_partagent_un_noeud_et_conservent_tous_les_produits():
    arbre = ArbrePrix()
    produits = [creer_produit(i, 100) for i in range(3)]
    for produit in produits:
        arbre.inserer(produit)
    assert len(arbre) == 3
    assert arbre.hauteur() == 1
    assert arbre.rechercher_intervalle(Decimal("100"), Decimal("100")) == produits


def test_intervalle_inverse_est_vide():
    arbre = ArbrePrix()
    arbre.inserer(creer_produit(0, 100))
    assert arbre.rechercher_intervalle(Decimal("200"), Decimal("100")) == []


def test_arbre_degenere_ne_depasse_pas_la_recursion():
    arbre = ArbrePrix()
    for i in range(1200):
        arbre.inserer(creer_produit(i, i + 1))
    assert arbre.hauteur() == 1200
    assert arbre.maximum() == Decimal("1200")


def test_un_arbre_insere_au_hasard_reste_bas():
    prix = list(range(1, 1001))
    random.Random(42).shuffle(prix)
    arbre = ArbrePrix()
    for i, valeur in enumerate(prix):
        arbre.inserer(creer_produit(i, valeur))
    assert arbre.hauteur() < 40


@pytest.mark.parametrize("graine", range(20))
def test_l_arbre_et_le_filtre_lineaire_donnent_le_meme_resultat(graine):
    hasard = random.Random(graine)
    produits = [creer_produit(i, hasard.randint(1, 1000)) for i in range(200)]
    arbre = ArbrePrix()
    for produit in produits:
        arbre.inserer(produit)
    minimum = Decimal(hasard.randint(1, 800))
    maximum = minimum + Decimal(hasard.randint(0, 200))
    assert arbre.rechercher_intervalle(minimum, maximum) == filtrer_lineaire(
        produits, minimum, maximum
    )
