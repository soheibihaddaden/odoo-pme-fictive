# =============================================================================
# __manifest__.py : la "carte d'identité" du module Odoo.
# Odoo lit ce dictionnaire pour savoir comment s'appelle le module, de quels
# autres modules il dépend et quels fichiers de données charger.
# =============================================================================
{
    # Nom affiché dans le menu Applications.
    'name': 'InfoMat Distribution - Paramétrage',
    # Version : "version d'Odoo" + "version du module".
    'version': '19.0.1.0.0',
    # Résumé d'une ligne.
    'summary': "Paramétrage d'Odoo pour InfoMat Distribution, PME fictive qui vend du matériel informatique",
    # Description longue (visible dans la fiche du module).
    'description': """
Installe et configure les applications dont la PME a besoin :
Ventes, Achats, Inventaire, Facturation (plan comptable français),
catégories de produits, entrepôt et utilisateurs par métier.
""",
    # Catégorie dans la liste des modules.
    'category': 'Customizations',
    # Auteur.
    'author': 'InfoMat Distribution (projet portfolio)',
    # Licence : la même que les modules Odoo Community.
    'license': 'LGPL-3',
    # DÉPENDANCES : installer ce module installe automatiquement tout ceci.
    'depends': [
        # Notre fiche société : installée AVANT la comptabilité (voir infomat_societe).
        'infomat_societe',
        # Localisation française : plan comptable, TVA 20 %, 10 %, 5,5 %...
        'l10n_fr_account',
        # Ventes avec devis (le module "sale" + la gestion des devis).
        'sale_management',
        # Achats : demandes de prix et bons de commande fournisseurs.
        'purchase',
        # Inventaire : entrepôt, réceptions, livraisons, stock.
        'stock',
        # Facturation : factures clients, factures fournisseurs, paiements.
        'account',
        # SMS de confirmation de livraison (installé d'office avec Inventaire) :
        # on en dépend pour que NOTRE réglage (désactivé) passe après le sien.
        'stock_sms',
    ],
    # Fichiers de données chargés à l'installation, DANS CET ORDRE.
    'data': [
        # 1. Les catégories de produits.
        'data/product_category.xml',
        # 2. L'entrepôt.
        'data/stock_warehouse.xml',
        # 3. Les utilisateurs et leurs droits.
        'data/res_users.xml',
        # 4. Les réglages de la société (SMS de livraison désactivés).
        'data/res_company_parametres.xml',
    ],
    # Le module peut être installé.
    'installable': True,
    # Ce n'est pas une "application" (pas d'icône dans le menu principal).
    'application': False,
}
