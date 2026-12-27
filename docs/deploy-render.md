# Déployer le backend sur Render

Le dépôt contient un Blueprint ([render.yaml](../render.yaml)) qui crée le service web Django :

- le build installe les dépendances et lance `collectstatic` ;
- au démarrage, le service lance `migrate`, puis gunicorn.

Celery tourne en mode *eager* (`CELERY_TASK_ALWAYS_EAGER=1`) : l'analyse Gemini s'exécute pendant la requête, donc pas besoin de Redis ni de worker payant.

## Ne jamais utiliser SQLite sur Render

Le disque d'un service Render est **effacé à chaque déploiement et à chaque redémarrage**. Une base SQLite y perd donc toutes ses données. La base doit être un **Postgres séparé** du service web.

| Option | Coût | Persistance |
|---|---|---|
| **Neon** (neon.tech), plan gratuit | 0 € (0,5 Go) | Les données restent ; la base se met en veille quand elle n'est pas utilisée. |
| **Render Postgres**, plan payant | Quelques $/mois | Les données restent, avec des sauvegardes. |
| Render Postgres gratuit | 0 € | **À éviter** : la base expire après 30 jours, puis est supprimée. |

## 1. Créer la base Postgres

**Neon :**
1. Créer un projet sur neon.tech, dans la région la plus proche de celle du service Render (par exemple Frankfurt).
2. Copier la *connection string*, de la forme `postgresql://user:pass@ep-xxx.eu-central-1.aws.neon.tech/neondb?sslmode=require`.

**Render Postgres (payant) :**
1. *New → Postgres*.
2. Une fois la base créée, copier l'*Internal Database URL*.

## 2. Créer le service depuis le Blueprint

1. Sur dashboard.render.com, choisir *New → Blueprint*, connecter GitHub et choisir le dépôt `Smart_Journal`, puis la branche à déployer.
2. Render lit `render.yaml` et demande les variables marquées `sync: false` :

| Variable | Valeur |
|---|---|
| `DATABASE_URL` | L'URL de l'étape 1 |
| `GEMINI_API_KEY` | Votre clé Gemini |
| `GOOGLE_CLIENT_ID` | Le Client ID OAuth (vide si non utilisé) |
| `VAPID_PRIVATE_KEY`, `VAPID_PUBLIC_KEY` | Clés générées en local avec `python manage.py generate_vapid_keys` (vides en attendant) |
| `VAPID_CONTACT_EMAIL` | Votre adresse de contact |

3. Cliquer sur *Apply*. `DJANGO_SECRET_KEY` est générée automatiquement. `ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS` reprennent automatiquement l'URL `*.onrender.com` du service.

## 3. Vérifier

- `https://smart-journal-api.onrender.com/api/health/` renvoie `{"status": "ok"}` (l'URL exacte est affichée sur la page du service).
- `/admin/` affiche la page de connexion avec ses styles.
- Pour créer un administrateur : onglet *Shell* du service, puis `python manage.py createsuperuser`. Le shell n'est disponible que sur les plans payants. En gratuit, créez un compte via l'API ou l'application, puis donnez-lui les droits `is_staff` / `is_superuser` depuis la console SQL de Neon.

## 4. Déploiements suivants

Chaque `git push` sur la branche choisie redéploie automatiquement. Les données restent dans Postgres, et les migrations s'appliquent au démarrage.

## Limites du plan gratuit

- **Mise en veille :** le service s'endort après environ 15 minutes sans requête. La requête suivante prend 30 à 60 secondes, le temps qu'il redémarre.
- **Tâches planifiées :** les *Cron Jobs* Render sont payants (facturés à la minute d'exécution). Si vous en créez, utilisez les mêmes variables d'environnement que le service web, avec :
  - `python manage.py send_reminders`, toutes les heures (`7 * * * *`) ;
  - `python manage.py generate_weekly_insights`, tous les jours à 06:00 (`0 6 * * *`).
- **Mémoire :** l'instance gratuite a 512 Mo de RAM, ce qui suffit pour 2 workers gunicorn.
