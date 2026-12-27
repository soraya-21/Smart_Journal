# Déployer le backend sur PythonAnywhere

Sur PythonAnywhere il n'y a ni Docker ni Redis. Le backend tourne donc ainsi :

- **Django** est servi par le WSGI de PythonAnywhere (onglet *Web*).
- **SQLite** (plan gratuit) ou **MySQL** (plans payants) sert de base de données.
- **Celery** est en mode *eager* (`CELERY_TASK_ALWAYS_EAGER=1`) : l'analyse Gemini s'exécute directement pendant la requête qui crée ou modifie une entrée (quelques secondes), sans worker ni Redis.
- **Les tâches périodiques** passent par l'onglet *Tasks* :
  - `send_reminders` toutes les heures ;
  - `generate_weekly_insights` tous les jours (la commande n'agit que le lundi).

> **Plan requis :** le plan gratuit limite les accès internet sortants à une liste blanche (risque de bloquer Gemini et les services de push) et n'autorise qu'une tâche planifiée par jour. Il faut un plan payant d'entrée de gamme pour les rappels toutes les heures et un accès internet sans restriction.

Dans la suite, `USER` est votre nom d'utilisateur PythonAnywhere. L'API sera accessible sur `https://USER.pythonanywhere.com/api/`.

## 1. Récupérer le code

Ouvrir une console *Bash* (onglet *Consoles*) :

```bash
git clone <url-du-repo> ~/Smart_Journal
cd ~/Smart_Journal
git checkout smart_journal-first-implementation
```

## 2. Environnement virtuel et dépendances

```bash
mkvirtualenv --python=python3.12 smart_journal   # ou la version la plus récente proposée
pip install -r backend/requirements-pythonanywhere.txt
```

## 3. Base de données

### Plan gratuit : SQLite

MySQL n'est pas disponible sur les comptes gratuits. SQLite (un simple fichier) convient pour un usage personnel. Il n'y a rien à créer : la ligne suivante dans le `.env` suffit, et `migrate` crée le fichier.

```ini
DATABASE_URL=sqlite:////home/USER/Smart_Journal/backend/db.sqlite3
```

Le fichier `db.sqlite3` contient toutes les données : sauvegardez-le régulièrement (téléchargement depuis l'onglet *Files*).

### Plan payant : MySQL

1. Onglet *Databases* : définir un mot de passe MySQL.
2. Créer une base nommée `smart_journal`. Son nom complet sera `USER$smart_journal`.
3. Noter le *Database host* (`USER.mysql.pythonanywhere-services.com`).
4. Ouvrir une console MySQL sur cette base et forcer l'encodage `utf8mb4` (sinon les emojis dans les entrées font échouer l'enregistrement) :

   ```sql
   ALTER DATABASE `USER$smart_journal` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

## 4. Fichier `.env`

Créer `~/Smart_Journal/.env` (il est lu automatiquement par `settings.py`) :

```ini
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=<python -c "import secrets; print(secrets.token_urlsafe(50))">
DJANGO_ALLOWED_HOSTS=USER.pythonanywhere.com
CSRF_TRUSTED_ORIGINS=https://USER.pythonanywhere.com
# Origine web + origines Capacitor (app mobile iOS / Android)
CORS_ALLOWED_ORIGINS=capacitor://localhost,https://localhost,http://localhost:5173

# Encoder les caractères spéciaux du mot de passe (@ -> %40, # -> %23...)
DATABASE_URL=mysql://USER:MOT_DE_PASSE_MYSQL@USER.mysql.pythonanywhere-services.com/USER$smart_journal?charset=utf8mb4

CELERY_TASK_ALWAYS_EAGER=1

GEMINI_API_KEY=<votre clé>
GEMINI_MODEL=gemini-2.5-flash
GEMINI_VERIFY_SSL=1

GOOGLE_CLIENT_ID=<client id>.apps.googleusercontent.com
VAPID_PRIVATE_KEY=<...>
VAPID_PUBLIC_KEY=<...>
VAPID_CONTACT_EMAIL=<votre adresse de contact>
```

Pour générer les clés VAPID une fois le virtualenv actif : `python backend/manage.py generate_vapid_keys`.

## 5. Migrations, fichiers statiques et administrateur

```bash
cd ~/Smart_Journal/backend
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

## 6. Application web

Onglet *Web* → *Add a new web app* → **Manual configuration** (pas l'assistant « Django ») → même version de Python que le virtualenv.

- **Source code :** `/home/USER/Smart_Journal/backend`
- **Virtualenv :** `/home/USER/.virtualenvs/smart_journal`
- **Static files :** URL `/static/` → répertoire `/home/USER/Smart_Journal/backend/staticfiles`
- **Force HTTPS :** activé

Remplacer le contenu du fichier WSGI (lien dans l'onglet *Web*) par :

```python
import os
import sys

path = "/home/USER/Smart_Journal/backend"
if path not in sys.path:
    sys.path.insert(0, path)

os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Cliquer sur **Reload**.

## 7. Tâches planifiées

Onglet *Tasks* :

| Fréquence | Commande |
|---|---|
| Toutes les heures, minute 7 | `/home/USER/.virtualenvs/smart_journal/bin/python /home/USER/Smart_Journal/backend/manage.py send_reminders` |
| Tous les jours, 06:00 UTC | `/home/USER/.virtualenvs/smart_journal/bin/python /home/USER/Smart_Journal/backend/manage.py generate_weekly_insights` |

## 8. Vérifier

- `https://USER.pythonanywhere.com/admin/` affiche la page de connexion avec ses styles.
- `curl -X POST https://USER.pythonanywhere.com/api/auth/register/ ...` crée un compte.
- Créer une entrée : son analyse doit être `done` dès la réponse. En cas d'erreur, consulter l'*error log* dans l'onglet *Web*.

## Mettre à jour

```bash
cd ~/Smart_Journal && git pull
workon smart_journal
pip install -r backend/requirements-pythonanywhere.txt
cd backend && python manage.py migrate && python manage.py collectstatic --noinput
```

Puis **Reload** dans l'onglet *Web*.

## Limites à connaître

- L'analyse étant synchrone, la création d'une entrée prend le temps de l'appel Gemini. En cas d'échec, l'entrée est quand même enregistrée et l'analyse passe en statut `failed`.
- PythonAnywhere ne propose qu'un sous-domaine `*.pythonanywhere.com` gratuit ; un domaine personnalisé nécessite un plan payant.
