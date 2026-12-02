"""Sensor que OBSERVA a fonte de dados.

A cada INTERVALO_SENSOR_SEGUNDOS ele lê a fonte e calcula o hash do conteúdo.
- hash igual ao da última vez → não faz nada (SkipReason)
- hash diferente (ou primeira verificação) → dispara o job de treino (RunRequest)

O 'cursor' é uma memória do sensor que o Dagster guarda entre as verificações:
aqui ele guarda o último hash visto.
"""

from dagster import DefaultSensorStatus, RunRequest, SensorEvaluationContext, SkipReason, sensor

from .config import FONTE_DADOS, INTERVALO_SENSOR_SEGUNDOS, calcular_hash, ler_fonte
from .jobs import treinar_modelo_job


@sensor(
    job=treinar_modelo_job,
    minimum_interval_seconds=INTERVALO_SENSOR_SEGUNDOS,
    default_status=DefaultSensorStatus.RUNNING,  # já começa ligado
    description="Dispara o treino quando o conteúdo da fonte de dados muda.",
)
def sensor_fonte_diabetes(context: SensorEvaluationContext):
    try:
        conteudo = ler_fonte()
    except Exception as erro:
        # Fonte fora do ar não deve derrubar o sensor: só pula esta verificação
        return SkipReason(f"Não consegui ler a fonte ({FONTE_DADOS}): {erro}")

    hash_atual = calcular_hash(conteudo)

    if hash_atual == context.cursor:
        return SkipReason(f"Fonte sem mudanças (sha256={hash_atual[:12]}...)")

    context.log.info(f"Mudança detectada! Novo sha256={hash_atual[:12]}...")
    context.update_cursor(hash_atual)

    # run_key: o Dagster nunca roda duas vezes com a mesma chave,
    # então o mesmo conteúdo não é treinado em duplicidade.
    return RunRequest(run_key=hash_atual, tags={"sha256_fonte": hash_atual})