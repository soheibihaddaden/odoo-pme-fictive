# 1. Cahier des charges : InfoMat Distribution

## Contexte

**InfoMat Distribution** est une PME fictive de 12 personnes basée à Lyon. Elle **revend du matériel informatique** (PC portables et fixes, écrans, périphériques, accessoires) à des entreprises de la région : cabinets, agences, écoles, commerces. Elle propose aussi l'installation des postes chez le client.

Aujourd'hui, l'activité est gérée avec des tableurs et un logiciel de facturation séparé :
- les devis sont faits sous Word, puis ressaisis dans le logiciel de facturation ;
- le stock est suivi dans un tableur mis à jour « quand on y pense » : on vend parfois du matériel qui n'est plus en rayon ;
- les factures fournisseurs ne sont pas rapprochées des réceptions : on paie parfois du matériel jamais reçu ;
- personne ne voit en temps réel le chiffre d'affaires ni ce qui reste à encaisser.

## Objectif

Remplacer ces outils par **un seul ERP, Odoo 19 Community**, qui couvre toute la chaîne : de l'achat chez le grossiste à l'encaissement du client.

## Périmètre

| Application Odoo | Besoin couvert |
| --- | --- |
| **Ventes** | Devis envoyés au client, transformés en commandes en un clic, sans ressaisie |
| **Achats** | Demandes de prix et commandes aux 3 fournisseurs habituels |
| **Inventaire** | Un entrepôt à Lyon, stock à jour à chaque réception et à chaque livraison |
| **Facturation** | Factures clients et fournisseurs, TVA française, suivi des paiements |

## Processus cibles

### Circuit de vente

```
Devis  ->  Commande client  ->  Livraison  ->  Facture client  ->  Paiement
(Commerciale)                  (Magasinière)   (Comptable)        (Comptable)
```

Règles de gestion :
- **RG1** : on facture ce qui a été **livré**, pas ce qui a été commandé (en cas de rupture, le client ne paie pas ce qu'il n'a pas reçu).
- **RG2** : les prix de vente sont hors taxes, avec la **TVA française à 20 %** ajoutée automatiquement.
- **RG3** : chaque client a ses conditions de paiement (30 jours ou paiement immédiat).

### Circuit d'achat

```
Demande de prix  ->  Commande fournisseur  ->  Réception  ->  Facture fournisseur
(Acheteur)                                     (Magasinière)   (Comptable)
```

Règles de gestion :
- **RG4** : une facture fournisseur se contrôle sur les quantités **reçues** (on ne paie pas ce qui n'est pas arrivé).
- **RG5** : chaque réception augmente le stock, chaque livraison le diminue, sans saisie manuelle.

## Utilisateurs et droits

| Personne | Métier | Ce qu'elle doit pouvoir faire |
| --- | --- | --- |
| Claire Martin | Commerciale | Devis et commandes clients |
| Karim Benali | Acheteur | Demandes de prix et commandes fournisseurs |
| Julie Petit | Magasinière | Réceptions et livraisons |
| Thomas Leroy | Comptable | Factures clients et fournisseurs, paiements |
| Administrateur | Gérant | Tout, y compris les réglages |

Principe du **moindre privilège** : chacun n'a que les droits de son métier, personne d'autre que le gérant n'est administrateur.

## Reprise des données

Au démarrage, il faut charger dans Odoo :
- les **3 fournisseurs** habituels ;
- les **8 clients** actifs ;
- le **catalogue de 16 articles** (15 produits stockés + 1 prestation d'installation).

Les données sont fournies en fichiers CSV (dossier `import/`). L'import doit pouvoir être **relancé sans créer de doublons**.

## Hors périmètre (phase 2)

- Site e-commerce, point de vente (caisse), CRM (pistes et opportunités).
- Comptabilité complète (rapprochement bancaire automatique, déclarations de TVA) : le cabinet comptable reste en charge du bilan.
- Gestion de plusieurs entrepôts, numéros de série, garanties.

## Critères de recette

La solution est acceptée si :
1. Un devis peut être transformé en commande, livré, facturé et payé sans aucune ressaisie.
2. La TVA à 20 % est calculée automatiquement sur chaque facture.
3. Le stock d'un produit augmente à la réception et baisse à la livraison.
4. Chaque utilisateur métier a uniquement les droits de son métier.
5. L'import des données peut être rejoué sans doublon.

Ces critères sont vérifiés automatiquement par les tests du dossier `tests/` (voir le README).
