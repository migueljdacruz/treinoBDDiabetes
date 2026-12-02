"""Configurações do workflow, lidas de variáveis de ambiente.

Cada valor tem um padrão que funciona localmente. No Docker, os valores
são trocados no docker-compose.yml, sem mexer no código.
"""

import hashlib
import os
from pathlib import Path

import requests

# Raiz do projeto (a pasta acima de dagster_diabetes/)
RAIZ = Path(__file__).resolve().parent.parent

# Fonte de dados: uma URL (http/https) OU o caminho de um arquivo local.
# O arquivo local é útil para testar o sensor: edite o arquivo e veja o Dagster reagir.
FONTE_DADOS = os.getenv(
    "DIABETES_FONTE",
    "https://raw.githubusercontent.com/plotly/datasets/master/diabetes.csv",
)

# Onde salvar a base baixada e os modelos treinados
PASTA_DADOS = Path(os.getenv("PASTA_DADOS", RAIZ / "dados"))
PASTA_MODELOS = Path(os.getenv("PASTA_MODELOS", RAIZ / "modelos"))

# De quanto em quanto tempo o sensor verifica a fonte
INTERVALO_SENSOR_SEGUNDOS = int(os.getenv("INTERVALO_SENSOR_SEGUNDOS", "60"))


def ler_fonte() -> bytes:
    """Lê o conteúdo bruto da fonte (URL ou arquivo local)."""
    if FONTE_DADOS.startswith(("http://", "https://")):
        resposta = requests.get(FONTE_DADOS, timeout=30)
        resposta.raise_for_status()  # erro HTTP (404, 500...) vira exceção
        return resposta.content
    return Path(FONTE_DADOS).read_bytes()


def calcular_hash(conteudo: bytes) -> str:
    """'Impressão digital' do arquivo: se 1 byte mudar, o hash muda totalmente."""
    return hashlib.sha256(conteudo).hexdigest()