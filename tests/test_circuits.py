"""
test_circuits.py : recette des deux circuits de bout en bout.

Chaque test crée de NOUVEAUX documents (commande, réception, facture...) :
on compare donc le stock AVANT et APRÈS plutôt que des valeurs absolues.
"""

# pytest.approx : comparer des montants décimaux sans souci d'arrondi.
import pytest

# Les fonctions du scénario de démonstration.
from circuit_complet import circuit_achat, circuit_vente, produit_par_reference, stock_disponible


def test_circuit_achat(odoo):
    """Commande fournisseur -> réception -> facture : le stock augmente."""
    # Stock du produit avant l'achat.
    produit = produit_par_reference(odoo, "ECR-002")
    stock_avant = stock_disponible(odoo, produit)
    # Achat de 3 écrans 27 pouces.
    resultat = circuit_achat(odoo, "__import__.fournisseur_ecranpro", [("ECR-002", 3)])
    # La demande de prix est devenue une commande confirmée.
    assert resultat["etat_commande"] == "purchase"
    # La réception porte le préfixe de l'entrepôt de Lyon.
    assert resultat["reception"].startswith("LYON/IN/")
    # La facture fournisseur est comptabilisée : 3 x 330 € HT + 20 % de TVA.
    assert resultat["etat_facture"] == "posted"
    assert resultat["total_facture"] == pytest.approx(3 * 330 * 1.2)
    # Le stock a augmenté de 3.
    assert stock_disponible(odoo, produit) == stock_avant + 3


def test_circuit_vente(odoo):
    """Devis -> commande -> livraison -> facture -> paiement : le stock baisse, la facture est payée."""
    # On approvisionne d'abord (la vente doit pouvoir être livrée).
    circuit_achat(odoo, "__import__.fournisseur_techdistrib", [("PORT-002", 2)])
    produit = produit_par_reference(odoo, "PORT-002")
    stock_avant = stock_disponible(odoo, produit)
    # Vente : 1 ThinkPad + 1 installation (service, non stocké).
    resultat = circuit_vente(odoo, "__import__.client_pixelcode", [("PORT-002", 1), ("SERV-001", 1)])
    # Le document est d'abord un devis, puis une commande confirmée.
    assert resultat["etat_devis"] == "draft"
    assert resultat["etat_commande"] == "sale"
    # Montants : (1 290 + 89) € HT et 20 % de TVA.
    assert resultat["montant_ht"] == pytest.approx(1379.0)
    assert resultat["tva"] == pytest.approx(275.8)
    # La livraison est faite depuis l'entrepôt de Lyon.
    assert resultat["livraison"].startswith("LYON/OUT/")
    # La facture est comptabilisée et entièrement payée.
    assert resultat["etat_facture"] == "posted"
    assert resultat["etat_paiement"] in ("paid", "in_payment")
    assert resultat["reste_a_payer"] == pytest.approx(0.0)
    # Le stock a baissé de 1.
    assert stock_disponible(odoo, produit) == stock_avant - 1
