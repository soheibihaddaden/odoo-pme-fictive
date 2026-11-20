# 3. Mode opératoire (guide utilisateur)

Guide pas à pas pour chaque métier, avec les menus et les boutons d'Odoo 19 en français.
Connexion : http://localhost:8069, avec l'identifiant de l'utilisateur et le mot de passe `infomat2026`.

---

## A. Importer des données depuis un CSV (administrateur)

1. Ouvrir la liste concernée, par exemple **Ventes > Produits > Produits**.
2. Cliquer sur l'icône ⚙️ (à côté du titre de la liste) > **Importer des enregistrements**.
3. **Télécharger un fichier de données** : choisir `import/produits.csv`.
4. Odoo associe chaque colonne à un champ (les en-têtes du fichier sont les noms techniques des champs).
5. Cliquer sur **Tester** : Odoo signale les erreurs sans rien enregistrer.
6. S'il n'y a pas d'erreur, cliquer sur **Importer**.

Ordre à respecter : fournisseurs, puis clients, puis produits.
Le script `scripts/importer_csv.py` fait exactement la même chose automatiquement.

---

## B. Circuit d'achat

### 1. Commander au fournisseur (Karim, acheteur)

1. **Achats > Commandes > Demandes de prix** > **Nouveau**.
2. **Fournisseur** : TechDistrib Europe.
3. Onglet **Produits** > **Ajouter un produit** : `PORT-001` (Dell Latitude 5440), quantité 5. Ajouter d'autres lignes si besoin.
4. Le document est une **demande de prix** : on peut l'envoyer au fournisseur par e-mail.
5. Quand le fournisseur accepte : **Confirmer la commande**. La demande de prix devient un **bon de commande** (P00001…).

Odoo crée automatiquement la réception attendue dans l'entrepôt.

### 2. Réceptionner la marchandise (Julie, magasinière)

1. **Inventaire > Vue d'ensemble** > carte **Réceptions**, ou bouton **Réception** depuis le bon de commande.
2. Ouvrir la réception `LYON/IN/…`, vérifier les quantités reçues.
3. **Valider**. Le stock augmente immédiatement.

### 3. Enregistrer la facture fournisseur (Thomas, comptable)

1. Depuis le bon de commande : **Créer des factures**, ou **Facturation > Fournisseurs > Factures fournisseurs**.
2. Renseigner la **date de facturation** (celle de la facture papier du fournisseur).
3. Vérifier les montants : Odoo propose les quantités **reçues** (règle RG4).
4. **Confirmer** : la facture est comptabilisée.

---

## C. Circuit de vente

### 1. Faire un devis (Claire, commerciale)

1. **Ventes > Commandes > Devis** > **Nouveau**.
2. **Client** : Cabinet Durand & Associés. Les conditions de paiement (30 jours) se remplissent seules.
3. **Ajouter un produit** : `PORT-001` quantité 2, `ECR-001` quantité 2, `ACC-002` quantité 2.
4. La TVA à 20 % et le total TTC se calculent automatiquement.
5. **Envoyer** le devis par e-mail au client (facultatif).

### 2. Confirmer la commande (Claire)

1. Quand le client accepte : **Confirmer**. Le devis devient une **commande client** (même numéro, S00001…).
2. Odoo crée automatiquement la livraison dans l'entrepôt et réserve le stock.

### 3. Livrer (Julie, magasinière)

1. **Inventaire > Vue d'ensemble** > carte **Bons de livraison**, ou bouton **Livraison** depuis la commande.
2. Ouvrir la livraison `LYON/OUT/…`, préparer les articles.
3. **Valider**. Le stock baisse immédiatement.

### 4. Facturer (Thomas, comptable)

1. **Ventes > À facturer > Commandes à facturer**, ouvrir la commande.
2. **Créer une facture** > **Créer brouillon**. Odoo facture les quantités **livrées** (règle RG1).
3. Vérifier puis **Confirmer** : la facture reçoit son numéro définitif.

### 5. Enregistrer le paiement (Thomas)

1. Sur la facture confirmée : **Payer**.
2. Choisir le **journal** (Banque), la date et le montant (proposé par défaut), puis **Créer un paiement**.
3. Le bandeau **Payé** s'affiche sur la facture.

---

## D. Suivre l'activité (gérant)

| Question | Où regarder |
| --- | --- |
| Combien ai-je vendu ce mois-ci ? | Ventes > Analyse > Ventes |
| Que reste-t-il à facturer ? | Ventes > À facturer > Commandes à facturer |
| Qui ne m'a pas encore payé ? | Facturation > Clients > Factures, filtre « Non payées » |
| Quel est mon stock ? | Inventaire > Analyse > Stock |
| Qu'ai-je acheté et à qui ? | Achats > Analyse > Achats |
