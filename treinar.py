"""Treina os dois modelos localmente e salva em modelos/.

Uso (com o venv ativado, na raiz do projeto):
    python treinar.py

No passo 2, o Dagster vai chamar as mesmas funções de diabetes_ml/modelo.py.
"""

import json
from pathlib import Path

import joblib
import pandas as pd
import sklearn

from diabetes_ml.modelo import treinar_e_avaliar

# Caminhos relativos a ESTE arquivo, e não à pasta de onde você rodou o comando.
# Assim o script funciona mesmo se for chamado de outra pasta.
RAIZ = Path(__file__).resolve().parent
ARQUIVO_DADOS = RAIZ / "diabetes.csv"
PASTA_MODELOS = RAIZ / "modelos"

# Nome do modelo → nome do arquivo salvo
MODELOS = {
    "logistica": "modelo_logistica.joblib",
    "arvore": "modelo_arvore.joblib",
}


def main() -> None:
    df = pd.read_csv(ARQUIVO_DADOS)
    print(f"Base carregada: {df.shape[0]} linhas, {df.shape[1]} colunas")

    PASTA_MODELOS.mkdir(exist_ok=True)
    todas_metricas = {"sklearn_version": sklearn.__version__}

    for tipo, nome_arquivo in MODELOS.items():
        pipeline, metricas = treinar_e_avaliar(df, tipo)

        caminho = PASTA_MODELOS / nome_arquivo
        joblib.dump(pipeline, caminho)
        todas_metricas[tipo] = metricas

        print(f"\n=== {tipo.upper()} → {caminho.name}")
        for nome, valor in metricas.items():
            print(f"  {nome:20s} {valor}")

    # Guarda as métricas junto dos modelos: dá para saber depois
    # como cada modelo salvo se saiu e com qual versão do sklearn foi treinado.
    (PASTA_MODELOS / "metricas.json").write_text(
        json.dumps(todas_metricas, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"\nMétricas salvas em {PASTA_MODELOS / 'metricas.json'}")


if __name__ == "__main__":
    main()