set -e
python manage.py migrate --noinput
if [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then python manage.py createsuperuser --noinput || true; fi
exec daphne -b 0.0.0.0 -p ${PORT:-8000} --proxy-headers config.asgi:application
