#!/bin/sh
set -e

python manage.py migrate --noinput
# Loads the CV content on the very first start only; admin edits are kept afterwards.
python manage.py load_cv

exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --access-logfile - \
    --forwarded-allow-ips="*"
