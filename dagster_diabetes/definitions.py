"""Ponto de entrada: reúne tudo o que o Dagster precisa carregar.

Rodar localmente (na raiz do projeto, com o venv ativado):
    dagster dev -m dagster_diabetes.definitions
"""

from dagster import Definitions

from .assets import base_diabetes, modelos_salvos, modelos_treinados
from .jobs import treinar_modelo_job
from .sensors import sensor_fonte_diabetes

defs = Definitions(
    assets=[base_diabetes, modelos_treinados, modelos_salvos],
    jobs=[treinar_modelo_job],
    sensors=[sensor_fonte_diabetes],
)