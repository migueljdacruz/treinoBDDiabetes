# Imagem oficial do Python 3.13 (mesma versão do seu .venv), versão "slim" = menor
FROM python:3.13-slim

# PYTHONUNBUFFERED: logs aparecem na hora no "docker compose logs"
# DAGSTER_HOME: onde o Dagster guarda histórico de execuções e o cursor do sensor
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DAGSTER_HOME=/opt/dagster/dagster_home

WORKDIR /opt/dagster/app

# 1º só os requirements: se o código mudar mas as bibliotecas não,
# o Docker reaproveita esta camada e não reinstala tudo
COPY requirements.txt requirements-dagster.txt ./
RUN pip install --no-cache-dir -r requirements-dagster.txt

# 2º o código
COPY diabetes_ml ./diabetes_ml
COPY dagster_diabetes ./dagster_diabetes

# Configuração da instância do Dagster
RUN mkdir -p $DAGSTER_HOME
COPY dagster.yaml $DAGSTER_HOME/dagster.yaml

EXPOSE 3000

# Sobe a interface web + o daemon (que roda o sensor).
# -h 0.0.0.0: aceita conexões de fora do container (do seu navegador)
CMD ["dagster", "dev", "-h", "0.0.0.0", "-p", "3000", "-m", "dagster_diabetes.definitions"]

# Fuso horário de Brasília (o container vem em UTC por padrão)
RUN apt-get update && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*
ENV TZ=America/Sao_Paulo