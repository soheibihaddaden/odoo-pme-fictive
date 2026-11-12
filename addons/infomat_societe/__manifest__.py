# =============================================================================
# __manifest__.py du module infomat_societe : la fiche d'identité de la société.
# Pourquoi un module séparé ? Odoo choisit le PLAN COMPTABLE au moment où le
# module Comptabilité s'installe, d'après le PAYS de la société. Ce module ne
# dépend que de "base" : Odoo l'installe donc AVANT la comptabilité, la société
# est déjà en France, et c'est le plan comptable français (TVA 20 %) qui est chargé.
# =============================================================================
{
    # Nom affiché.
    'name': 'InfoMat Distribution - Société',
    # Version d'Odoo + version du module.
    'version': '19.0.1.0.0',
    # Résumé.
    'summary': 'Fiche société d\'InfoMat Distribution (pays, devise, coordonnées)',
    # Catégorie.
    'category': 'Customizations',
    # Auteur.
    'author': 'InfoMat Distribution (projet portfolio)',
    # Licence.
    'license': 'LGPL-3',
    # Une seule dépendance : le socle d'Odoo.
    'depends': ['base'],
    # Données chargées à l'installation.
    'data': ['data/res_company.xml'],
    # Installable.
    'installable': True,
}
