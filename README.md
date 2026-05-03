# IdentiGuinée — Application Django
## MIABE Hackathon 2026 | Projet GN-02

### Installation

```bash
# 1. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Appliquer les migrations
python manage.py migrate

# 4. Charger les données NaissanceChain
python manage.py loaddata naissancechain/fixtures/actes.json

# 5. Créer un superutilisateur (optionnel)
python manage.py createsuperuser

# 6. Lancer le serveur
python manage.py runserver
```

Accéder à l'application : http://127.0.0.1:8000

### Structure
- `portail/` — Portail citoyen (demandes, suivi, téléchargement)
- `naissancechain/` — Registre blockchain et vérification SC2
- `documents/` — Génération PDF certifié avec QR code SC3

### Données de test NaissanceChain
| N° Enregistrement     | Nom      | Prénom    |
|-----------------------|----------|-----------|
| GN-CNK-1995-00482     | Diallo   | Fatoumata |
| GN-KIN-2001-01234     | Camara   | Mamadou   |
| GN-LAB-1988-00891     | Bah      | Aissatou  |
| GN-NZE-1978-00234     | Kourouma | Sékou     |
| GN-KAN-2005-03891     | Traoré   | Mariama   |
