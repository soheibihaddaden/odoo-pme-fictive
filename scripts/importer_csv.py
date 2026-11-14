"""
importer_csv.py : importe les fournisseurs, les clients et le catalogue produits
depuis les fichiers CSV du dossier import/.

Il utilise la méthode "load" d'Odoo : c'est EXACTEMENT ce que fait l'écran
"Importer des enregistrements" de l'interface. Les fichiers CSV sont donc aussi
importables à la main (voir docs/03-mode-operatoire.md).

Grâce à la colonne "id" (identifiant externe), relancer l'import MET À JOUR les
enregistrements au lieu de créer des doublons.

Utilisation : python scripts/importer_csv.py
"""

# csv : lire les fichiers CSV.
import csv
# sys : code de sortie du programme (0 = succès, 1 = erreur).
import sys

# Notre client JSON-2 et le dossier racine du projet.
from odoo_client import RACINE, OdooClient, OdooError

# Ordre d'import : (fichier, modèle Odoo). Les fournisseurs et clients d'abord,
# le catalogue ensuite (l'ordre compte quand un fichier fait référence à un autre).
FICHIERS = [
    ("fournisseurs.csv", "res.partner"),
    ("clients.csv", "res.partner"),
    ("produits.csv", "product.template"),
]


def lire_csv(chemin):
    """Renvoie (colonnes, lignes) : la 1re ligne du fichier et toutes les suivantes."""
    # utf-8-sig : accepte aussi les CSV enregistrés par Excel (avec un "BOM").
    with open(chemin, encoding="utf-8-sig", newline="") as fichier:
        # csv.reader découpe chaque ligne en liste de valeurs (gère les guillemets).
        lignes = list(csv.reader(fichier))
    # Première ligne = noms techniques des champs Odoo ; le reste = les données.
    return lignes[0], lignes[1:]


def importer(client, nom_fichier, modele):
    """Importe un fichier CSV dans un modèle et renvoie la liste des ids importés."""
    # Lecture du fichier.
    colonnes, lignes = lire_csv(RACINE / "import" / nom_fichier)
    # Appel de model.load(fields, data) : création OU mise à jour, ligne par ligne.
    resultat = client.call(modele, "load", fields=colonnes, data=lignes)
    # load renvoie {"ids": [...] ou False, "messages": [...]}.
    erreurs = [m for m in resultat["messages"] if m.get("type") == "error"]
    # En cas d'erreur, Odoo annule TOUT le fichier : on affiche les raisons.
    if erreurs or not resultat["ids"]:
        for message in erreurs:
            # "rows" indique les lignes concernées (comptées à partir de 0, sans l'en-tête).
            ligne = message.get("rows", {}).get("from", 0) + 2
            print(f"  ERREUR {nom_fichier} ligne {ligne} : {message['message']}")
        raise OdooError(f"import de {nom_fichier} annulé")
    # Les avertissements n'empêchent pas l'import, mais on les montre.
    for message in resultat["messages"]:
        if message.get("type") == "warning":
            print(f"  avertissement {nom_fichier} : {message['message']}")
    # Succès : on renvoie les ids.
    return resultat["ids"]


def main():
    """Point d'entrée : importe les trois fichiers et affiche un résumé."""
    # Client configuré à partir du fichier .env.
    client = OdooClient.depuis_env()
    try:
        # On importe chaque fichier dans l'ordre défini plus haut.
        for nom_fichier, modele in FICHIERS:
            ids = importer(client, nom_fichier, modele)
            print(f"{nom_fichier:<18} -> {len(ids):>2} enregistrements importés dans {modele}")
    except OdooError as erreur:
        # Une erreur : message clair et code de sortie 1.
        print(f"Échec : {erreur}")
        return 1
    # Tout s'est bien passé.
    return 0


# Exécuté seulement quand on lance le fichier directement (pas lors d'un import).
if __name__ == "__main__":
    sys.exit(main())
