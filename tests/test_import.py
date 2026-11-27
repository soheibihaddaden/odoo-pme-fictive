"""
test_import.py : vérifie l'import CSV (fournisseurs, clients, produits).
"""

# Les fonctions du script d'import.
from importer_csv import FICHIERS, importer, lire_csv
# Le dossier racine du projet.
from odoo_client import RACINE


def test_import_ne_cree_pas_de_doublons(odoo):
    """Relancer l'import met à jour les enregistrements au lieu de les dupliquer."""
    # On compte les produits avant.
    avant = odoo.call("product.template", "search_count", domain=[("default_code", "!=", False)])
    # On réimporte les trois fichiers.
    for nom_fichier, modele in FICHIERS:
        importer(odoo, nom_fichier, modele)
    # Même nombre après : les identifiants externes ont évité les doublons.
    apres = odoo.call("product.template", "search_count", domain=[("default_code", "!=", False)])
    assert apres == avant
    # Et chaque ligne du CSV correspond à exactement un produit, retrouvé par son identifiant
    # externe (colonne "id", enregistrée par Odoo dans le module "__import__"). On ne compte
    # pas tous les produits de la base : une reprise de données (projet odoo-migration-excel)
    # peut en avoir ajouté d'autres.
    colonnes, lignes = lire_csv(RACINE / "import" / "produits.csv")
    noms = [ligne[colonnes.index("id")] for ligne in lignes]
    externes = odoo.search_read(
        "ir.model.data",
        [("module", "=", "__import__"), ("model", "=", "product.template"), ("name", "in", noms)],
        ["name"],
    )
    assert sorted(e["name"] for e in externes) == sorted(noms)


def test_produit_importe_correctement(odoo):
    """Un produit du CSV a la bonne catégorie, le suivi de stock et les bonnes règles."""
    produit = odoo.search_read(
        "product.template", [("default_code", "=", "PORT-001")],
        ["categ_id", "is_storable", "list_price", "invoice_policy", "purchase_method", "taxes_id"],
    )[0]
    assert produit["categ_id"][1] == "Matériel informatique / Ordinateurs portables"
    # Produit stocké : Odoo suit sa quantité en stock.
    assert produit["is_storable"] is True
    assert produit["list_price"] == 1190.0
    # On facture ce qui est LIVRÉ (pas ce qui est commandé).
    assert produit["invoice_policy"] == "delivery"
    # On contrôle la facture fournisseur sur ce qui est REÇU.
    assert produit["purchase_method"] == "receive"
    # La TVA à 20 % est appliquée automatiquement.
    taxe = odoo.read("account.tax", produit["taxes_id"], ["amount"])[0]
    assert taxe["amount"] == 20.0


def test_client_importe_avec_conditions_de_paiement(odoo):
    """Un client du CSV a son pays et ses conditions de paiement à 30 jours."""
    partenaire = odoo.search_read(
        "res.partner", [("name", "=", "Cabinet Durand & Associés")],
        ["country_id", "property_payment_term_id", "customer_rank", "is_company"],
    )[0]
    assert partenaire["country_id"][1] == "France"
    assert partenaire["property_payment_term_id"][1] == "30 jours"
    assert partenaire["customer_rank"] >= 1
    assert partenaire["is_company"] is True
