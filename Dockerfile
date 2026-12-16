FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get install -y --no-install-recommends libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY site/requirements.txt site/requirements.txt
RUN pip install -r site/requirements.txt
COPY . .
WORKDIR /app/site
CMD gunicorn -b 0.0.0.0:${PORT:-8080} -w 1 --threads 8 --timeout 120 app:app
