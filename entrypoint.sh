#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

# Collect static files (for production use)
if [ "$DJANGO_COLLECTSTATIC" = "1" ]; then
    echo "Collecting static files..."
    python manage.py collectstatic --noinput
fi

# Apply database migrations
if [ "$DJANGO_MIGRATE" = "1" ]; then
    echo "Applying database migrations..."
    python manage.py migrate
fi

# Start the server
if [ "$DJANGO_ENV" = "production" ]; then
    echo "Starting Gunicorn server..."
    exec gunicorn server.wsgi:application --bind 0.0.0.0:8402 --workers 4
else
    echo "Starting Django development server..."
    exec python manage.py runserver 0.0.0.0:8402
fi