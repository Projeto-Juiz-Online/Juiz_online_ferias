FROM python:3.10-slim

# Instala o cliente do Docker para o Flask conseguir invocar as jaulas de execucao
RUN apt-get update && apt-get install -y --no-install-recommends docker-cli curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instala dependencias do projeto
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && pip install --no-cache-dir gunicorn

# Copia todo o codigo fonte
COPY . .

# Expoe a porta padrao
EXPOSE 5000

# Gunicorn com timeout controlado e reciclagem periodica de workers
CMD ["gunicorn", "--workers", "4", "--timeout", "60", "--max-requests", "500", "--max-requests-jitter", "50", "--bind", "0.0.0.0:5000", "run:app"]
