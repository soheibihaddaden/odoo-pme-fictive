"""
test_parametrage.py : vérifie que le paramétrage livré correspond au cahier
des charges (docs/01-cahier-des-charges.md) : société, comptabilité française,
entrepôt, catégories et droits des utilisateurs.
"""

# parametrize : lancer le même test avec plusieurs jeux de données.
import pytest


def test_societe_francaise_en_euros(odoo):
    """La société est en France, en euros, avec le plan comptable français."""
    # On lit la société principale (id 1 dans une base neuve, on la cherche par nom).
    societe = odoo.search_read(
        "res.company", [("name", "=", "InfoMat Distribution")],
        ["country_id", "currency_id", "chart_template", "city"],
    )[0]
    # many2one renvoyé par Odoo : [id, "libellé"] -> on compare le libellé.
    assert societe["country_id"][1] == "France"
    assert societe["currency_id"][1] == "EUR"
    # "fr" = plan comptable général français (et non le plan générique).
    assert societe["chart_template"] == "fr"
    assert societe["city"] == "Lyon"


def test_tva_par_defaut_20_pourcent(odoo):
    """Les taxes par défaut à la vente et à l'achat sont la TVA à 20 %."""
    societe = odoo.search_read(
        "res.company", [("name", "=", "InfoMat Distribution")],
        ["account_sale_tax_id", "account_purchase_tax_id"],
    )[0]
    # On lit les deux taxes.
    taxes = odoo.read(
        "account.tax",
        [societe["account_sale_tax_id"][0], societe["account_purchase_tax_id"][0]],
        ["amount", "type_tax_use"],
    )
    # Une taxe de vente et une taxe d'achat, toutes les deux à 20 %.
    assert sorted(t["type_tax_use"] for t in taxes) == ["purchase", "sale"]
    assert all(t["amount"] == 20.0 for t in taxes)


def test_entrepot_de_lyon(odoo):
    """L'entrepôt est renommé, avec le code LYON utilisé dans les numéros de documents."""
    entrepot = odoo.search_read("stock.warehouse", [], ["name", "code"], limit=1)[0]
    assert entrepot == {"id": entrepot["id"], "name": "Entrepôt de Lyon", "code": "LYON"}


def test_categories_de_produits(odoo):
    """Les 5 familles de produits existent sous "Matériel informatique"."""
    categories = odoo.search_read(
        "product.category", [("parent_id.name", "=", "Matériel informatique")], ["name"]
    )
    assert sorted(c["name"] for c in categories) == [
        "Accessoires", "Ordinateurs fixes", "Ordinateurs portables", "Périphériques", "Écrans",
    ]


def test_sms_de_livraison_desactives(odoo):
    """Aucun SMS (payant) n'est envoyé aux clients à la livraison."""
    societe = odoo.search_read(
        "res.company", [("name", "=", "InfoMat Distribution")], ["stock_text_confirmation"]
    )[0]
    assert societe["stock_text_confirmation"] is False


# Matrice des droits : (identifiant de connexion, groupe attendu).
UTILISATEURS = [
    ("claire.martin@infomat-distribution.example", "sales_team.group_sale_salesman"),
    ("karim.benali@infomat-distribution.example", "purchase.group_purchase_user"),
    ("julie.petit@infomat-distribution.example", "stock.group_stock_user"),
    ("thomas.leroy@infomat-distribution.example", "account.group_account_invoice"),
]


@pytest.mark.parametrize("login,groupe", UTILISATEURS)
def test_chaque_metier_a_son_droit(odoo, login, groupe):
    """Chaque utilisateur a le groupe de son métier..."""
    user = odoo.search_read("res.users", [("login", "=", login)], ["id"])[0]
    # has_group(groupe) : vrai si l'utilisateur a ce groupe (directement ou hérité).
    assert odoo.call("res.users", "has_group", ids=[user["id"]], group_ext_id=groupe) is True


@pytest.mark.parametrize("login,groupe", UTILISATEURS)
def test_aucun_metier_n_est_administrateur(odoo, login, groupe):
    """... et aucun n'a les droits d'administration (principe du moindre privilège)."""
    user = odoo.search_read("res.users", [("login", "=", login)], ["id"])[0]
    assert odoo.call("res.users", "has_group", ids=[user["id"]], group_ext_id="base.group_system") is False
