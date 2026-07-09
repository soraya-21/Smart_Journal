# Journal Intelligent

Une application de journal quotidien où l'IA analyse ton humeur au fil du temps, détecte des patterns et te donne des insights sur ton bien-être mental.

Tu écris une ou plusieurs entrées par jour ; chaque entrée est analysée automatiquement (score d'humeur, émotions, thèmes) via Google Gemini, et un dashboard te montre l'évolution de ton humeur, tes thèmes récurrents, et une synthèse hebdomadaire générée par l'IA.

## Fonctionnalités

### Journal
- Écriture de **plusieurs entrées par jour** (pas de limite à une par jour).
- **Analyse automatique** de chaque entrée (asynchrone, via Celery + Gemini) : score d'humeur (-1 à +1), émotions détectées, thèmes, résumé.
- Édition et **suppression** des entrées (avec confirmation).
- Saisie rapide depuis le **Dashboard** (avec sélecteur de date).

### Visualisation
- **Dashboard** : courbe d'humeur dans le temps (moyenne journalière si plusieurs entrées le même jour), humeur moyenne par jour de semaine, thèmes récurrents, dernier insight hebdomadaire.
- **Calendrier** mensuel indiquant les jours avec au moins une entrée.
- **Notes** : liste chronologique de toutes les entrées (date, heure, aperçu, score).
- Rafraîchissement automatique du dashboard (polling) pendant qu'une analyse est en cours.

### Insights hebdomadaires
- Synthèse générée par l'IA chaque semaine (patterns détectés, recommandations), combinant l'analyse Gemini et des corrélations statistiques (pandas) calculées côté serveur.

### Comptes et authentification
- Inscription/connexion par email + mot de passe (JWT).
- **Connexion avec Google** (Google Identity Services).
- Page **Profil** : fuseau horaire, changement de mot de passe (comptes email uniquement), activation/désactivation des rappels, choix du thème.

### Rappels quotidiens (PWA + Web Push)
- App installable (PWA) avec service worker.
- **Notification push quotidienne à 18h** (heure locale de l'utilisateur), sautée automatiquement si une entrée a déjà été écrite ce jour-là.

### Thèmes
- Deux thèmes de couleurs (**Tropical** et **Bleu océan**), chacun avec variante claire/sombre automatique, persistés localement.

## Stack technique

- **Backend** : Django 5 + Django REST Framework, PostgreSQL, JWT (djangorestframework-simplejwt)
- **Analyse IA** : Google Gemini (appels REST directs via `httpx`, pas de SDK)
- **Tâches asynchrones** : Celery + Redis (analyse d'entrée, synthèse hebdomadaire, rappels push)
- **Frontend** : React + TypeScript + Vite, React Query, React Router, Recharts
- **PWA** : vite-plugin-pwa, Web Push (VAPID)
- **Infra dev** : Docker Compose (postgres, redis, backend, celery_worker, celery_beat, frontend)

## Lancer le projet

### Prérequis
- Docker et Docker Compose
- Une clé API Gemini (gratuite) : https://aistudio.google.com/apikey

### 1. Configuration

Copier le fichier d'exemple et renseigner les valeurs :

```bash
cp .env.example .env
```

Variables à renseigner dans `.env` :

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Clé API Gemini (obligatoire pour l'analyse d'humeur) |
| `DJANGO_SECRET_KEY` | Clé secrète Django (n'importe quelle chaîne aléatoire en dev) |
| `POSTGRES_PASSWORD` | Mot de passe Postgres (dev local, valeur libre) |
| `GOOGLE_CLIENT_ID` / `VITE_GOOGLE_CLIENT_ID` | Optionnel, pour activer "Se connecter avec Google" (Client ID OAuth depuis Google Cloud Console) |
| `VAPID_PRIVATE_KEY` / `VAPID_PUBLIC_KEY` / `VITE_VAPID_PUBLIC_KEY` | Optionnel, pour activer les notifications push (voir ci-dessous) |

Les autres variables ont des valeurs par défaut fonctionnelles pour du dev local.

### 2. Lancer la stack

```bash
docker compose up -d
```

Ceci démarre : `postgres`, `redis`, `backend` (migrations automatiques au démarrage), `celery_worker`, `celery_beat`, `frontend`.

- Frontend : http://localhost:5173
- API backend : http://localhost:8000/api

### 3. (Optionnel) Générer les clés VAPID pour les notifications push

```bash
docker compose exec backend python manage.py generate_vapid_keys
```

Coller les valeurs affichées dans `.env`, puis redémarrer le frontend et le backend :

```bash
docker compose up -d --force-recreate backend frontend
```

### 4. (Optionnel) Configurer Google Sign-In

1. Créer un projet sur [Google Cloud Console](https://console.cloud.google.com/).
2. APIs & Services → OAuth consent screen → configurer (mode "Testing" suffit en local).
3. APIs & Services → Credentials → Create Credentials → OAuth client ID → type **Web application**.
4. Ajouter `http://localhost:5173` comme "Authorized JavaScript origin" (pas de redirect URI ni de client secret nécessaires).
5. Copier le Client ID dans `.env` (`GOOGLE_CLIENT_ID` et `VITE_GOOGLE_CLIENT_ID`), puis redémarrer.

### Commandes utiles

```bash
# Voir les logs
docker compose logs -f backend
docker compose logs -f celery_worker

# Lancer les tests backend
docker compose exec backend python manage.py test

# Créer un superutilisateur (accès /admin/)
docker compose exec backend python manage.py createsuperuser

# Arrêter la stack
docker compose down
```

## Notes de développement

- La vérification TLS pour les appels Gemini peut être désactivée (`GEMINI_VERIFY_SSL=0`) uniquement en local, si un proxy d'entreprise intercepte le trafic HTTPS. Cette option doit rester active en production.
- Le port Postgres exposé côté hôte est `5433` (et non `5432`) pour éviter un conflit avec une éventuelle instance Postgres déjà installée sur la machine.
