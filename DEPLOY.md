# Portfolio – deployment notes

Live at **https://mkocloud.ddns.net**, running on this machine with Docker Compose:

- `web`: Django + Gunicorn (static files served by WhiteNoise)
- `caddy`: HTTPS (Let's Encrypt, auto-renewing), HTTP→HTTPS redirect, serves `/media/`

Data lives in Docker volumes, so rebuilding or restarting never loses it:

| Volume                    | Contents                          |
|---------------------------|-----------------------------------|
| `portfolio_db_data`       | SQLite database (`/data`)         |
| `portfolio_media`         | Uploaded photo and CV (`/media`)  |
| `portfolio_caddy_data`    | HTTPS certificates                |

All commands below run from `~/portfolio`.

## First time only: create your admin login

```bash
docker compose exec web python manage.py createsuperuser
```

Then sign in at https://mkocloud.ddns.net/admin/ to edit content, upload a photo
(Profile → Photo) or replace the CV (Profile → CV file), and read contact messages.

## Everyday commands

```bash
docker compose ps                      # status
docker compose logs -f web             # Django logs (Ctrl+C to stop)
docker compose logs -f caddy           # web server / certificate logs
docker compose restart                 # restart both
docker compose down                    # stop (data is kept)
docker compose up -d                   # start
```

The containers start automatically after a reboot (`restart: unless-stopped`).

## Deploy code or design changes

```bash
docker compose up -d --build
```

Migrations run automatically on start. Content you edited in the admin is kept:
the CV loader only fills the database when it is empty. To reset the content to
what is in `core/management/commands/load_cv.py` (contact messages are kept):

```bash
docker compose exec web python manage.py load_cv --force
```

## Backups

```bash
mkdir -p ~/portfolio-backups
docker run --rm -v portfolio_db_data:/data -v portfolio_media:/media \
  -v ~/portfolio-backups:/backup alpine \
  tar czf /backup/portfolio-$(date +%F).tar.gz /data /media
```

Restore: stop the stack, then extract the archive into the same volumes
(`tar xzf ... -C /`) with the same `docker run` mounts, and start again.

## Local development

```bash
.venv/bin/python manage.py tailwind runserver   # http://127.0.0.1:8000, rebuilds CSS on save
```

Local development uses its own `data/` and `media/` folders, separate from production.

## Configuration

Settings come from `.env` (not in git, readable only by you). See `.env.example`.
If the domain changes, update `SITE_DOMAIN`, `DJANGO_ALLOWED_HOSTS` and
`DJANGO_CSRF_TRUSTED_ORIGINS`, then `docker compose up -d`.

Requirements on the host: ports 80 and 443 open in firewalld and forwarded on the
router, and the No-IP hostname pointing to the current public IP.
