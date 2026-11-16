"""
circuit_complet.py : déroule les deux circuits de la PME via l'API JSON-2,
en appelant les MÊMES boutons que ceux de l'interface.

  Circuit achat : demande de prix -> commande fournisseur -> réception en stock
                  -> facture fournisseur
  Circuit vente : devis -> commande client -> livraison -> facture client
                  -> paiement

Le circuit achat passe en premier : il remplit le stock que la vente va livrer.
Utilisation : python scripts/circuit_complet.py
"""

# date : la date du jour pour la facture fournisseur.
from datetime import date
# sys : code de sortie du programme.
import sys

# Notre client JSON-2.
from odoo_client import OdooClient, OdooError

# Traduction des états techniques d'Odoo pour l'affichage.
ETATS = {
    "draft": "brouillon",
    "sale": "commande confirmée",
    "purchase": "commande confirmée",
    "posted": "comptabilisée",
    "paid": "payée",
    "in_payment": "en cours de paiement",
    "not_paid": "non payée",
}


def etat(code):
    """Renvoie le libellé français d'un état (ou le code s'il est inconnu)."""
    return ETATS.get(code, code)


def produit_par_reference(client, reference):
    """Renvoie l'id de la VARIANTE de produit (product.product) d'après sa référence interne.

    Les lignes de commande pointent vers product.product (la variante), pas vers
    product.template (la fiche produit) : sans variantes, il y en a une par fiche.
    """
    trouves = client.search_read("product.product", [("default_code", "=", reference)], ["id"], limit=1)
    if not trouves:
        raise OdooError(f"produit {reference} introuvable : lancez d'abord scripts/importer_csv.py")
    return trouves[0]["id"]


def stock_disponible(client, product_id):
    """Quantité en stock d'un produit (champ calculé qty_available)."""
    return client.read("product.product", [product_id], ["qty_available"])[0]["qty_available"]


def valider_transfert(client, picking_id):
    """Valide une réception ou une livraison (bouton "Valider") et vérifie qu'elle est faite."""
    # button_validate renvoie True, ou une "action" (fenêtre) si Odoo a besoin d'une
    # décision (ex. livraison partielle). Ici les quantités sont complètes.
    resultat = client.call("stock.picking", "button_validate", ids=[picking_id])
    # On relit l'état : "done" = Fait.
    transfert = client.read("stock.picking", [picking_id], ["name", "state"])[0]
    if transfert["state"] != "done":
        raise OdooError(f"le transfert {transfert['name']} n'est pas validé (état {transfert['state']}, réponse {resultat})")
    # On renvoie le nom du document, par exemple LYON/IN/00001.
    return transfert["name"]


def circuit_achat(client, fournisseur_xmlid, lignes):
    """Achète des produits à un fournisseur. lignes = [(référence, quantité), ...]."""
    # Le fournisseur, retrouvé par l'identifiant externe donné à l'import CSV.
    fournisseur_id = client.ref(fournisseur_xmlid)
    # Lignes de commande. [0, 0, {...}] = commande Odoo "créer une ligne liée".
    commande_lignes = []
    for reference, quantite in lignes:
        product_id = produit_par_reference(client, reference)
        commande_lignes.append([0, 0, {"product_id": product_id, "product_qty": quantite}])

    # 1. Demande de prix (état "draft").
    po_id = client.create("purchase.order", {"partner_id": fournisseur_id, "order_line": commande_lignes})
    # 2. Bouton "Confirmer la commande" : la demande de prix devient un bon de commande.
    client.call("purchase.order", "button_confirm", ids=[po_id])
    commande = client.read("purchase.order", [po_id], ["name", "state", "picking_ids"])[0]

    # 3. Réception : Odoo a créé le transfert entrant, on le valide.
    reception = valider_transfert(client, commande["picking_ids"][0])

    # 4. Bouton "Créer une facture" : brouillon de facture fournisseur.
    client.call("purchase.order", "action_create_invoice", ids=[po_id])
    facture_id = client.read("purchase.order", [po_id], ["invoice_ids"])[0]["invoice_ids"][0]
    # Une facture fournisseur doit avoir une date de facture avant d'être comptabilisée.
    client.write("account.move", [facture_id], {"invoice_date": date.today().isoformat()})
    # 5. Bouton "Comptabiliser" : la facture est enregistrée en comptabilité.
    client.call("account.move", "action_post", ids=[facture_id])
    facture = client.read("account.move", [facture_id], ["name", "state", "amount_total"])[0]

    # Résumé renvoyé à l'appelant (et utilisé par les tests).
    return {
        "commande": commande["name"],
        "commande_id": po_id,
        "etat_commande": client.read("purchase.order", [po_id], ["state"])[0]["state"],
        "reception": reception,
        "facture": facture["name"],
        "facture_id": facture_id,
        "etat_facture": facture["state"],
        "total_facture": facture["amount_total"],
    }


def circuit_vente(client, client_xmlid, lignes):
    """Vend des produits à un client, jusqu'au paiement. lignes = [(référence, quantité), ...]."""
    # Le client, retrouvé par son identifiant externe.
    partner_id = client.ref(client_xmlid)
    # Lignes du devis (product_uom_qty = quantité commandée).
    devis_lignes = []
    for reference, quantite in lignes:
        product_id = produit_par_reference(client, reference)
        devis_lignes.append([0, 0, {"product_id": product_id, "product_uom_qty": quantite}])

    # 1. Devis (état "draft").
    so_id = client.create("sale.order", {"partner_id": partner_id, "order_line": devis_lignes})
    devis = client.read("sale.order", [so_id], ["name", "state", "amount_untaxed", "amount_tax", "amount_total"])[0]

    # 2. Bouton "Confirmer" : le devis devient une commande client (état "sale").
    client.call("sale.order", "action_confirm", ids=[so_id])
    commande = client.read("sale.order", [so_id], ["state", "picking_ids"])[0]

    # 3. Livraison : Odoo a créé le transfert sortant, la magasinière le valide.
    livraison = valider_transfert(client, commande["picking_ids"][0])

    # 4. Bouton "Créer une facture" : c'est un ASSISTANT (une petite fenêtre).
    #    On le crée avec le contexte "active_ids" = la commande, comme l'interface.
    contexte = {"active_model": "sale.order", "active_ids": [so_id], "active_id": so_id}
    # "delivered" = facturer ce qui a été livré (règle de facturation des produits).
    assistant_id = client.create("sale.advance.payment.inv", {"advance_payment_method": "delivered"}, context=contexte)
    client.call("sale.advance.payment.inv", "create_invoices", ids=[assistant_id], context=contexte)
    facture_id = client.read("sale.order", [so_id], ["invoice_ids"])[0]["invoice_ids"][0]
    # 5. Bouton "Confirmer" de la facture : elle reçoit son numéro définitif.
    client.call("account.move", "action_post", ids=[facture_id])

    # 6. Bouton "Enregistrer un paiement" : autre assistant, lancé depuis la facture.
    contexte_paiement = {"active_model": "account.move", "active_ids": [facture_id]}
    paiement_id = client.create("account.payment.register", {}, context=contexte_paiement)
    client.call("account.payment.register", "action_create_payments", ids=[paiement_id], context=contexte_paiement)
    facture = client.read("account.move", [facture_id], ["name", "state", "payment_state", "amount_total", "amount_residual"])[0]

    # Résumé.
    return {
        "devis": devis["name"],
        "commande_id": so_id,
        "etat_devis": devis["state"],
        "etat_commande": commande["state"],
        "montant_ht": devis["amount_untaxed"],
        "tva": devis["amount_tax"],
        "montant_ttc": devis["amount_total"],
        "livraison": livraison,
        "facture": facture["name"],
        "facture_id": facture_id,
        "etat_facture": facture["state"],
        "etat_paiement": facture["payment_state"],
        "reste_a_payer": facture["amount_residual"],
    }


def main():
    """Déroule le scénario de démonstration et affiche chaque document créé."""
    client = OdooClient.depuis_env()
    try:
        # Achat chez le grossiste : 5 PC portables, 5 écrans et 20 câbles HDMI.
        achat = circuit_achat(client, "__import__.fournisseur_techdistrib", [("PORT-001", 5), ("ECR-001", 5), ("ACC-002", 20)])
        print("CIRCUIT ACHAT")
        print(f"  Commande fournisseur : {achat['commande']} ({etat(achat['etat_commande'])})")
        print(f"  Réception            : {achat['reception']} (faite)")
        print(f"  Facture fournisseur  : {achat['facture']} ({etat(achat['etat_facture'])}, {achat['total_facture']:.2f} € TTC)")

        # Vente : 2 PC + 2 écrans + 2 câbles HDMI au Cabinet Durand.
        vente = circuit_vente(client, "__import__.client_durand", [("PORT-001", 2), ("ECR-001", 2), ("ACC-002", 2)])
        print("CIRCUIT VENTE")
        print(f"  Devis                : {vente['devis']} ({vente['montant_ht']:.2f} € HT + {vente['tva']:.2f} € de TVA = {vente['montant_ttc']:.2f} € TTC)")
        print(f"  Commande client      : {vente['devis']} ({etat(vente['etat_commande'])})")
        print(f"  Livraison            : {vente['livraison']} (faite)")
        print(f"  Facture client       : {vente['facture']} ({etat(vente['etat_facture'])})")
        print(f"  Paiement             : {etat(vente['etat_paiement'])}, reste à payer {vente['reste_a_payer']:.2f} €")
    except OdooError as erreur:
        print(f"Échec : {erreur}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
