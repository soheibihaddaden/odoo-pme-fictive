# Odoo pour une PME fictive : InfoMat Distribution

Mise en place d'**Odoo 19 Community** pour **InfoMat Distribution**, une PME fictive de Lyon qui revend du matériel informatique aux entreprises.
Le projet couvre le travail d'un **consultant fonctionnel ERP** : recueil du besoin, paramétrage, reprise des données, recette et documentation utilisateur.

Poste visé : **consultant fonctionnel ERP / Odoo**.

## Ce que contient le projet

| Livrable | Contenu |
| --- | --- |
| [Cahier des charges](docs/01-cahier-des-charges.md) | Contexte de la PME, processus cibles, règles de gestion, utilisateurs, critères de recette |
| [Dossier de paramétrage](docs/02-parametrage.md) | Chaque choix de configuration : valeur, où il se règle dans Odoo, comment il est livré |
| [Mode opératoire](docs/03-mode-operatoire.md) | Guide pas à pas par métier : import CSV, circuit d'achat, circuit de vente, suivi |
| Installation Docker | Odoo 19 + PostgreSQL 17 en une commande |
| Modules de paramétrage | `infomat_societe` (fiche société) et `infomat_config` (applications, entrepôt, catégories, utilisateurs, réglages) |
| Reprise des données | 3 fournisseurs, 8 clients et 16 articles en CSV, importables à la main ou par script, sans doublon |
| Circuit complet | Script qui déroule achat → réception → facture fournisseur, puis devis → commande → livraison → facture → paiement |
| Recette automatisée | 18 tests PyTest qui vérifient le paramétrage et les circuits sur le vrai Odoo |

**Applications installées** : Ventes, Achats, Inventaire, Facturation, avec la comptabilité française (plan comptable général, TVA 20 %).

## Installation

Prérequis : **Docker** (avec Docker Compose) et **Python 3.10 ou plus récent**.

```bash
git clone https://github.com/soheibihaddaden/odoo-pme-fictive.git
cd odoo-pme-fictive

# Environnement Python pour les scripts et les tests
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Installation complète : base, modules, clé API, import des CSV (environ 1 minute)
./scripts/init.sh
```

Ouvrir ensuite http://localhost:8069 :

| Utilisateur | Identifiant | Mot de passe |
| --- | --- | --- |
| Administrateur (gérant) | `admin` | `admin` |
| Claire Martin (commerciale) | `claire.martin@infomat-distribution.example` | `infomat2026` |
| Karim Benali (acheteur) | `karim.benali@infomat-distribution.example` | `infomat2026` |
| Julie Petit (magasinière) | `julie.petit@infomat-distribution.example` | `infomat2026` |
| Thomas Leroy (comptable) | `thomas.leroy@infomat-distribution.example` | `infomat2026` |

> Ces mots de passe sont ceux d'une base de démonstration locale. Toutes les coordonnées sont fictives (domaines `.example`).

## Dérouler le circuit complet

```bash
.venv/bin/python scripts/circuit_complet.py
```

Exemple de résultat :

```
CIRCUIT ACHAT
  Commande fournisseur : P00001 (commande confirmée)
  Réception            : LYON/IN/00001 (faite)
  Facture fournisseur  : FACTU/2026/12/0001 (comptabilisée, 6438.00 € TTC)
CIRCUIT VENTE
  Devis                : S00001 (2863.80 € HT + 572.76 € de TVA = 3436.56 € TTC)
  Commande client      : S00001 (commande confirmée)
  Livraison            : LYON/OUT/00001 (faite)
  Facture client       : FAC/2026/00001 (comptabilisée)
  Paiement             : payée, reste à payer 0.00 €
```

Les documents créés sont visibles dans l'interface. Le même circuit se fait à la main en suivant le [mode opératoire](docs/03-mode-operatoire.md).

## Lancer la recette automatisée

```bash
.venv/bin/pytest
```

| Fichier | Ce qui est vérifié |
| --- | --- |
| `tests/test_parametrage.py` | Société en France et en euros, plan comptable français, TVA 20 %, entrepôt LYON, catégories, SMS désactivés, droits de chaque métier, aucun utilisateur métier administrateur |
| `tests/test_import.py` | Import rejouable sans doublon, produits et clients importés avec les bonnes règles |
| `tests/test_circuits.py` | Circuit d'achat (le stock augmente) et circuit de vente jusqu'au paiement (le stock baisse, la facture est payée) |

Ce sont des tests d'**intégration** : ils parlent au vrai Odoo lancé par Docker, par l'API JSON-2.

## Comment ça marche

### L'API JSON-2

Les scripts utilisent **l'API JSON-2 d'Odoo 19**, qui remplace XML-RPC et JSON-RPC (dépréciées) :

```
POST http://localhost:8069/json/2/<modèle>/<méthode>
Authorization: bearer <clé API>
X-Odoo-Database: infomat

{"ids": [42], "context": {"lang": "fr_FR"}}
```

Le corps contient les arguments **nommés** de la méthode Python appelée. Exemple : `sale.order/action_confirm` est le bouton « Confirmer » d'un devis. Le client est dans [scripts/odoo_client.py](scripts/odoo_client.py), commenté ligne par ligne.

### Arborescence

```
addons/
├── infomat_societe/          # fiche société (installée AVANT la facturation, voir docs/02)
└── infomat_config/           # applications, entrepôt, catégories, utilisateurs, réglages
config/odoo.conf              # configuration du serveur Odoo
docker-compose.yml            # Odoo 19 + PostgreSQL 17
import/                       # fournisseurs.csv, clients.csv, produits.csv
scripts/
├── init.sh                   # installation complète en une commande
├── odoo_client.py            # client de l'API JSON-2
├── importer_csv.py           # import des CSV (méthode "load", comme l'écran d'import)
└── circuit_complet.py        # circuit achat + circuit vente
tests/                        # recette automatisée (PyTest)
docs/                         # cahier des charges, paramétrage, mode opératoire
```

## Repartir de zéro

```bash
docker compose down -v      # supprime les conteneurs ET les données
./scripts/init.sh           # réinstalle tout
```

## Suite logique

Le projet [odoo-migration-excel](https://github.com/soheibihaddaden/odoo-migration-excel) reprend cette base pour un cas plus technique : migrer les données d'un « ancien logiciel » (fichier Excel) vers Odoo, avec gestion des doublons, des erreurs et un rapport d'import.
