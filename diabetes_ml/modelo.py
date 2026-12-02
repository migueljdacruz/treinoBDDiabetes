"""Construção, treino e avaliação dos modelos de diabetes.

Ideia central: TODO o pré-processamento fica DENTRO do Pipeline.
Assim, quando o modelo é salvo com joblib, o tratamento dos dados vai junto,
e o app (ou qualquer outro lugar) aplica exatamente o mesmo tratamento do treino.
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

# ---------------------------------------------------------------------------
# Constantes da base
# ---------------------------------------------------------------------------
ALVO = "Outcome"

FEATURES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]

# Colunas em que 0 é impossível (ninguém tem glicose ou pressão 0),
# então o 0 significa "dado faltante".
# Pregnancies fica de fora: 0 gestações é um valor real.
COLUNAS_ZERO_E_FALTANTE = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
OUTRAS_COLUNAS = [c for c in FEATURES if c not in COLUNAS_ZERO_E_FALTANTE]

RANDOM_STATE = 42


# ---------------------------------------------------------------------------
# Pipelines
# ---------------------------------------------------------------------------
def criar_preprocessador() -> ColumnTransformer:
    """Trata os zeros inválidos como faltantes e imputa pela mediana.

    Truque: SimpleImputer(missing_values=0) considera o 0 como "faltante".
    Isso substitui o antigo `df.replace(0, np.nan)` feito fora do pipeline.
    A mediana é calculada só com os valores diferentes de zero do TREINO.
    """
    return ColumnTransformer(
        transformers=[
            # Aplica a imputação só nas colunas onde 0 é inválido
            (
                "zeros_para_mediana",
                SimpleImputer(missing_values=0, strategy="median"),
                COLUNAS_ZERO_E_FALTANTE,
            ),
            # As demais colunas passam sem alteração
            ("demais", "passthrough", OUTRAS_COLUNAS),
        ]
    )


def criar_pipeline(tipo: str) -> Pipeline:
    """Cria o pipeline completo (pré-processamento + modelo).

    tipo: "logistica" ou "arvore"
    """
    if tipo == "logistica":
        return Pipeline(
            steps=[
                ("preprocessamento", criar_preprocessador()),
                # Regressão logística é sensível à escala → padroniza
                ("scaler", StandardScaler()),
                ("model", LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)),
            ]
        )
    if tipo == "arvore":
        return Pipeline(
            steps=[
                ("preprocessamento", criar_preprocessador()),
                # Árvores NÃO precisam de StandardScaler: elas só comparam
                # "valor > limite", então a escala não muda o resultado.
                ("model", DecisionTreeClassifier(max_depth=4, random_state=RANDOM_STATE)),
            ]
        )
    raise ValueError(f"Tipo de modelo desconhecido: {tipo!r} (use 'logistica' ou 'arvore')")


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
def validar_dados(df: pd.DataFrame) -> None:
    """Falha cedo, com mensagem clara, se a base não tiver o formato esperado."""
    faltando = [c for c in FEATURES + [ALVO] if c not in df.columns]
    if faltando:
        raise ValueError(f"Colunas faltando na base: {faltando}")
    if df.empty:
        raise ValueError("A base está vazia")


def separar_treino_teste(df: pd.DataFrame):
    """80% treino / 20% teste, estratificado pelo alvo (mesma divisão do T2)."""
    X = df[FEATURES]
    y = df[ALVO]
    return train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y)


# ---------------------------------------------------------------------------
# Treino e avaliação
# ---------------------------------------------------------------------------
def avaliar(pipeline: Pipeline, X_test, y_test) -> dict:
    """Calcula as métricas no conjunto de teste."""
    y_pred = pipeline.predict(X_test)
    y_proba = pipeline.predict_proba(X_test)[:, 1]
    return {
        "acuracia": round(accuracy_score(y_test, y_pred), 3),
        "precisao": round(precision_score(y_test, y_pred), 3),
        "recall": round(recall_score(y_test, y_pred), 3),
        "f1": round(f1_score(y_test, y_pred), 3),
        "auc": round(roc_auc_score(y_test, y_proba), 3),
        # .tolist() porque arrays do numpy não viram JSON diretamente
        "matriz_confusao": confusion_matrix(y_test, y_pred).tolist(),
    }


def treinar_e_avaliar(df: pd.DataFrame, tipo: str):
    """Treina um modelo e devolve (pipeline_treinado, métricas).

    Etapas:
      1. separa treino/teste
      2. validação cruzada (5 folds) só no treino → estimativa estável
      3. treina no treino inteiro
      4. avalia no teste (dados que o modelo nunca viu)
    """
    validar_dados(df)
    X_train, X_test, y_train, y_test = separar_treino_teste(df)

    pipeline = criar_pipeline(tipo)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=cv, scoring="accuracy")

    pipeline.fit(X_train, y_train)

    metricas = avaliar(pipeline, X_test, y_test)
    metricas["cv_acuracia_media"] = round(float(cv_scores.mean()), 3)
    metricas["cv_acuracia_desvio"] = round(float(cv_scores.std()), 3)
    metricas["n_treino"] = len(X_train)
    metricas["n_teste"] = len(X_test)
    return pipeline, metricas