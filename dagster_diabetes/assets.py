"""Assets do workflow: cada um é um 'produto' que o Dagster materializa.

    base_diabetes  →  modelos_treinados  →  modelos_salvos
    (download)        (treino)              (salvar em disco)

O Dagster descobre a ordem sozinho pelos parâmetros de cada função:
`modelos_treinados(base_diabetes)` só roda depois de `base_diabetes`.
"""

import io
import json
import shutil
from datetime import datetime

import joblib
import pandas as pd
import sklearn
from dagster import AssetExecutionContext, MaterializeResult, MetadataValue, asset

from diabetes_ml.modelo import treinar_e_avaliar, validar_dados

from .config import FONTE_DADOS, PASTA_DADOS, PASTA_MODELOS, calcular_hash, ler_fonte

TIPOS_MODELO = ["logistica", "arvore"]


def tabela_markdown(df: pd.DataFrame) -> str:
    """Converte um DataFrame em tabela Markdown (para mostrar na interface do Dagster)."""
    linhas = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    for _, linha in df.iterrows():
        linhas.append("| " + " | ".join(str(v) for v in linha) + " |")
    return "\n".join(linhas)


# ---------------------------------------------------------------------------
# 1) Download da base
# ---------------------------------------------------------------------------
@asset(group_name="ingestao", description="Baixa a base Pima da fonte e valida o formato.")
def base_diabetes(context: AssetExecutionContext) -> pd.DataFrame:
    conteudo = ler_fonte()
    sha256 = calcular_hash(conteudo)

    df = pd.read_csv(io.BytesIO(conteudo))
    validar_dados(df)  # falha aqui se faltar coluna → não treina com base quebrada

    # Guarda uma cópia do CSV baixado (útil para conferir o que foi usado)
    PASTA_DADOS.mkdir(parents=True, exist_ok=True)
    (PASTA_DADOS / "diabetes.csv").write_bytes(conteudo)

    # Metadados aparecem na interface do Dagster, na página do asset
    context.add_output_metadata({
        "fonte": FONTE_DADOS,
        "sha256": sha256,
        "linhas": len(df),
        "colunas": len(df.columns),
        "diabeticos (%)": round(float(df["Outcome"].mean() * 100), 1),
        "amostra": MetadataValue.md(tabela_markdown(df.head())),
    })
    context.log.info(f"Base baixada: {len(df)} linhas, sha256={sha256[:12]}...")

    # .attrs viaja junto com o DataFrame até o próximo asset
    df.attrs["sha256"] = sha256
    return df


# ---------------------------------------------------------------------------
# 2) Treino
# ---------------------------------------------------------------------------
@asset(group_name="treino", description="Treina Regressão Logística e Árvore de Decisão.")
def modelos_treinados(context: AssetExecutionContext, base_diabetes: pd.DataFrame) -> dict:
    resultado = {}
    metadados = {}

    for tipo in TIPOS_MODELO:
        pipeline, metricas = treinar_e_avaliar(base_diabetes, tipo)
        resultado[tipo] = {"pipeline": pipeline, "metricas": metricas}

        context.log.info(f"{tipo}: acurácia={metricas['acuracia']} auc={metricas['auc']}")
        metadados[f"{tipo}_acuracia"] = metricas["acuracia"]
        metadados[f"{tipo}_cv_acuracia"] = metricas["cv_acuracia_media"]
        metadados[f"{tipo}_auc"] = metricas["auc"]
        metadados[f"{tipo}_recall"] = metricas["recall"]

    context.add_output_metadata(metadados)
    # Repassa o hash da base para o próximo asset registrar
    resultado["sha256_dados"] = base_diabetes.attrs.get("sha256")
    return resultado


# ---------------------------------------------------------------------------
# 3) Salvar os modelos
# ---------------------------------------------------------------------------
@asset(group_name="saida", description="Salva os modelos (versão atual + histórico) em disco.")
def modelos_salvos(context: AssetExecutionContext, modelos_treinados: dict) -> MaterializeResult:
    versao = datetime.now().strftime("%Y%m%d_%H%M%S")
    pasta_versao = PASTA_MODELOS / "versoes" / versao
    pasta_versao.mkdir(parents=True, exist_ok=True)

    info = {
        "versao": versao,
        "sha256_dados": modelos_treinados["sha256_dados"],
        "sklearn_version": sklearn.__version__,
        "run_id": context.run.run_id,
    }

    for tipo in TIPOS_MODELO:
        caminho = pasta_versao / f"modelo_{tipo}.joblib"
        joblib.dump(modelos_treinados[tipo]["pipeline"], caminho)
        info[tipo] = modelos_treinados[tipo]["metricas"]

    (pasta_versao / "metricas.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Copia a versão nova para a raiz de modelos/: é dali que o app.py lê.
    # As versões antigas continuam em modelos/versoes/ (histórico).
    for arquivo in pasta_versao.iterdir():
        shutil.copy2(arquivo, PASTA_MODELOS / arquivo.name)

    context.log.info(f"Modelos salvos em {pasta_versao}")
    return MaterializeResult(metadata={
        "versao": versao,
        "pasta": str(pasta_versao),
        "arquivos": ", ".join(sorted(a.name for a in pasta_versao.iterdir())),
    })