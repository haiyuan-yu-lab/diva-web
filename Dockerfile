FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE 1

RUN mkdir /app
WORKDIR /app


# Install dependencies
COPY requirements.txt /app/
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Install nano and other dependencies
RUN apt-get update && apt-get install -y \
    nginx \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*


COPY . /app/

# Make entrypoint script executable
RUN chmod 766 entrypoint.sh


# Collect static files (for production use)
# RUN python manage.py collectstatic --noinput

# Run entrypoint script
# Server
EXPOSE 8402
# STOPSIGNAL SIGINT
ENTRYPOINT ["./entrypoint.sh"]
# ENTRYPOINT ["python", "manage.py"]
# CMD ["runserver", "0.0.0.0:8402"]
# CMD ["gunicorn", "server.wsgi:application", "--bind", "0.0.0.0:8000"]


