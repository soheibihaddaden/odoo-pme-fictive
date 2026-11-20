# 2. Dossier de paramétrage

Ce document liste chaque choix de configuration, **où** il se règle dans Odoo et **comment** il est livré dans ce projet. Tout le paramétrage est livré sous forme de modules et de fichiers : une nouvelle base se configure à l'identique en une commande (`./scripts/init.sh`), sans clic oublié.

## Société

| Paramètre | Valeur | Où dans Odoo | Livré par |
| --- | --- | --- | --- |
| Raison sociale | InfoMat Distribution | Paramètres > Sociétés | module `infomat_societe` |
| Adresse | 12 rue de la République, 69002 Lyon | Paramètres > Sociétés | module `infomat_societe` |
| Pays | France | Paramètres > Sociétés | module `infomat_societe` |
| Devise | Euro (EUR) | Paramètres > Sociétés | module `infomat_societe` |
| Langue | Français, fuseau Europe/Paris | Préférences utilisateur | `--load-language fr_FR` + module `infomat_config` |

> **Point d'attention** : Odoo choisit le plan comptable au moment où l'application Facturation s'installe, d'après le **pays de la société**. La fiche société est donc dans un module à part (`infomat_societe`), installé **avant** la facturation. Sans cette précaution, Odoo charge le plan comptable générique (TVA à 15 %, dollar).

## Comptabilité

| Paramètre | Valeur | Livré par |
| --- | --- | --- |
| Plan comptable | Plan comptable général français (PCG) | dépendance `l10n_fr_account` |
| TVA par défaut à la vente | 20 % | plan comptable français |
| TVA par défaut à l'achat | 20 % | plan comptable français |
| Conditions de paiement | 30 jours ou paiement immédiat, par client et par fournisseur | colonnes du CSV d'import |

## Inventaire

| Paramètre | Valeur | Où dans Odoo | Livré par |
| --- | --- | --- | --- |
| Entrepôt | « Entrepôt de Lyon », code `LYON` | Inventaire > Configuration > Gestion de l'entrepôt | module `infomat_config` |
| Numéros de documents | `LYON/IN/…` (réceptions), `LYON/OUT/…` (livraisons) | automatique, d'après le code | module `infomat_config` |
| SMS de confirmation de livraison | **Désactivé** (service payant, inutile ici) | Inventaire > Configuration > Paramètres | module `infomat_config` |

## Catalogue

Catégories (module `infomat_config`) :

```
Matériel informatique
├── Ordinateurs portables
├── Ordinateurs fixes
├── Écrans
├── Périphériques
└── Accessoires
```

Règles appliquées à chaque produit (colonnes du fichier `import/produits.csv`) :

| Champ Odoo | Valeur | Pourquoi |
| --- | --- | --- |
| Type (`type`) | Biens (`consu`) ; Service pour l'installation | |
| Suivre l'inventaire (`is_storable`) | Oui pour le matériel | le stock est suivi (RG5) |
| Politique de facturation (`invoice_policy`) | Quantités livrées (`delivery`) | on facture ce qui est livré (RG1) |
| Contrôle des factures fournisseur (`purchase_method`) | Quantités reçues (`receive`) | on paie ce qui est reçu (RG4) |
| Référence interne (`default_code`) | `PORT-001`, `ECR-002`… | recherche rapide, clé de l'import |

La prestation « Installation et paramétrage d'un poste » est un **service** facturé à la commande (`order`) : il n'y a rien à livrer.

## Utilisateurs et droits

Livrés par le module `infomat_config` (fichier `data/res_users.xml`). Mot de passe de démonstration : `infomat2026`.

| Utilisateur | Ventes | Achats | Inventaire | Facturation | Administration |
| --- | --- | --- | --- | --- | --- |
| Claire Martin (commerciale) | Utilisateur : mes documents seulement | – | – | – | – |
| Karim Benali (acheteur) | – | Utilisateur | – | – | – |
| Julie Petit (magasinière) | – | – | Utilisateur | – | – |
| Thomas Leroy (comptable) | – | – | – | Facturation | – |
| Administrateur (gérant) | Administrateur | Administrateur | Administrateur | Administrateur | Oui |

## Données importées

| Fichier | Modèle Odoo | Lignes | Clé anti-doublon |
| --- | --- | --- | --- |
| `import/fournisseurs.csv` | Contacts (`res.partner`) | 3 | colonne `id` (identifiant externe) |
| `import/clients.csv` | Contacts (`res.partner`) | 8 | colonne `id` |
| `import/produits.csv` | Produits (`product.template`) | 16 | colonne `id` |

La colonne `id` donne à chaque ligne un **identifiant externe** : si on réimporte le fichier, Odoo reconnaît les enregistrements et les met à jour au lieu de les recréer.
