#!/usr/bin/env bash
# =============================================================================
# init.sh : installe TOUT depuis zéro, en une commande.
#   1. démarre PostgreSQL ;
#   2. crée la base "infomat" et installe nos modules (donc Ventes, Achats,
#      Inventaire, Facturation et le plan comptable français), en français ;
#   3. démarre Odoo ;
#   4. génère une clé API pour l'administrateur et l'écrit dans .env ;
#   5. importe les fournisseurs, les clients et le catalogue depuis les CSV.
# Utilisation (depuis la racine du projet) : ./scripts/init.sh
# =============================================================================

# -e : arrêter au premier échec ; -u : erreur si une variable n'existe pas ;
# -o pipefail : un échec au milieu d'un "|" compte comme un échec.
set -euo pipefail

# On se place à la racine du projet (le parent du dossier de ce script).
cd "$(dirname "$0")/.."

# Fichier .env : créé à partir du modèle s'il n'existe pas encore.
if [ ! -f .env ]; then
    cp .env.example .env
fi

echo "1/5 Démarrage de PostgreSQL..."
# -d : en arrière-plan. On ne lance que le service "db" pour l'instant.
docker compose up -d db

echo "2/5 Création de la base et installation des modules (1 à 2 minutes)..."
# "run --rm" : conteneur Odoo temporaire, supprimé à la fin.
#   -d infomat          : nom de la base (créée si elle n'existe pas)
#   -i infomat_config   : module à installer (il entraîne toutes ses dépendances)
#   --load-language     : charge la traduction française
#   --stop-after-init   : s'arrêter une fois l'installation terminée
#   --log-level=warn    : n'afficher que les avertissements et les erreurs
docker compose run --rm odoo odoo -d infomat -i infomat_config --load-language fr_FR --stop-after-init --log-level=warn

echo "3/5 Démarrage d'Odoo..."
docker compose up -d odoo

echo "4/5 Création d'une clé API pour l'administrateur..."
# "odoo shell" ouvre une console Python connectée à la base. On lui envoie un
# petit programme (entre les deux PY) qui génère la clé et l'affiche.
CLE=$(docker compose run --rm -T odoo odoo shell -d infomat --no-http --log-level=warn <<'PY' 2>/dev/null | sed -n 's/^CLE_API=//p'
# L'administrateur créé avec la base.
admin = env.ref('base.user_admin')
# Clé sans date d'expiration (scope None = accès à toute l'API), au nom de l'admin.
cle = env['res.users.apikeys'].with_user(admin).sudo()._generate(None, 'scripts-infomat', None)
# Le shell n'enregistre rien sans commit explicite.
env.cr.commit()
# On affiche la clé avec un repère pour la retrouver dans la sortie.
print("CLE_API=" + cle)
PY
)
# Une clé valide fait 40 caractères : sinon on s'arrête.
if [ "${#CLE}" -ne 40 ]; then
    echo "Impossible de générer la clé API." >&2
    exit 1
fi
# On remplace la ligne ODOO_API_KEY=... du fichier .env.
sed -i "s/^ODOO_API_KEY=.*/ODOO_API_KEY=${CLE}/" .env

echo "    Attente du démarrage complet d'Odoo..."
# On interroge la page de connexion jusqu'à obtenir une réponse HTTP 200 (2 min max).
for _ in $(seq 1 60); do
    if [ "$(curl -s -o /dev/null -w '%{http_code}' "http://localhost:${ODOO_PORT:-8069}/web/login")" = "200" ]; then
        break
    fi
    sleep 2
done

echo "5/5 Import des fournisseurs, clients et produits..."
# On utilise le Python de l'environnement virtuel s'il existe.
PYTHON=python3
if [ -x .venv/bin/python ]; then
    PYTHON=.venv/bin/python
fi
"$PYTHON" scripts/importer_csv.py

echo
echo "Terminé : http://localhost:${ODOO_PORT:-8069}  (identifiant : admin / mot de passe : admin)"
