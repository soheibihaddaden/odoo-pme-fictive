"""
conftest.py : réglages communs à tous les tests (PyTest le charge automatiquement).

Ces tests sont des tests d'INTÉGRATION : ils parlent au vrai Odoo lancé par
docker compose (scripts/init.sh). Ils vérifient le paramétrage livré au client
et les circuits de bout en bout, comme le ferait une recette fonctionnelle.
"""

# pytest : le framework de test.
import pytest

# Le dossier scripts/ est importable grâce à "pythonpath = scripts" (pytest.ini).
from odoo_client import OdooClient, OdooError


@pytest.fixture(scope="session")
def odoo():
    """Client JSON-2 partagé par tous les tests (créé une seule fois par session)."""
    try:
        # Client configuré depuis .env.
        client = OdooClient.depuis_env()
        # Petit appel de vérification : Odoo répond-il ?
        client.call("res.company", "search_count", domain=[])
    except Exception as erreur:  # serveur arrêté, clé absente, mauvaise URL...
        # On SAUTE les tests (au lieu d'échouer) avec la raison.
        pytest.skip(f"Odoo n'est pas joignable ({erreur}). Lancez d'abord ./scripts/init.sh")
    # yield : les tests utilisent le client, puis on reprend ici à la fin.
    yield client


# On ré-exporte OdooError pour les tests qui veulent vérifier un refus.
__all__ = ["OdooError"]
