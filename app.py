"""App Streamlit para prever diabetes com os dois modelos treinados.

Uso:
    python treinar.py          # gera os modelos em modelos/ (só na primeira vez)
    streamlit run app.py
"""

from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

PASTA_MODELOS = Path(__file__).resolve().parent / "modelos"


# @st.cache_resource: o Streamlit roda o script inteiro de novo a cada clique.
# Com o cache, os modelos são carregados do disco só uma vez.
@st.cache_resource
def carregar_modelos():
    return {
        "Regressão Logística": joblib.load(PASTA_MODELOS / "modelo_logistica.joblib"),
        "Árvore de Decisão": joblib.load(PASTA_MODELOS / "modelo_arvore.joblib"),
    }


st.title("Previsão de Diabetes")

try:
    modelos = carregar_modelos()
except FileNotFoundError:
    st.error("Modelos não encontrados em modelos/. Rode primeiro: python treinar.py")
    st.stop()

# Campos do formulário. Digitar 0 em Glicose, Pressão, Pele, Insulina ou IMC
# é tratado como "não informado": o pipeline troca pela mediana do treino.
pregnancies = st.number_input("Número de gestações", min_value=0, max_value=20, value=1)
glucose = st.number_input("Glicose", min_value=0, max_value=300, value=120)
blood_pressure = st.number_input("Pressão arterial", min_value=0, max_value=200, value=70)
skin_thickness = st.number_input("Espessura da pele", min_value=0, max_value=100, value=20)
insulin = st.number_input("Insulina", min_value=0, max_value=900, value=80)
bmi = st.number_input("IMC", min_value=0.0, max_value=70.0, value=25.0, step=0.1)
dpf = st.number_input(
    "Histórico familiar (DiabetesPedigreeFunction)",
    min_value=0.0, max_value=3.0, value=0.5, step=0.01,
)
age = st.number_input("Idade", min_value=1, max_value=120, value=30)

st.caption("Deixe 0 em Glicose, Pressão, Pele, Insulina ou IMC se não souber o valor.")

if st.button("Prever"):
    # Os nomes das colunas precisam ser IGUAIS aos do treino
    entrada = pd.DataFrame([{
        "Pregnancies": pregnancies,
        "Glucose": glucose,
        "BloodPressure": blood_pressure,
        "SkinThickness": skin_thickness,
        "Insulin": insulin,
        "BMI": bmi,
        "DiabetesPedigreeFunction": dpf,
        "Age": age,
    }])

    # Mesmo código para os dois modelos: um loop em vez de copiar e colar
    for nome, pipeline in modelos.items():
        pred = pipeline.predict(entrada)[0]
        proba = pipeline.predict_proba(entrada)[0][1]

        st.subheader(nome)
        st.write("Resultado: **diabético**" if pred == 1 else "Resultado: **não diabético**")
        # :.1% já multiplica por 100 e coloca o símbolo de porcentagem
        st.write(f"Probabilidade de diabetes: {proba:.1%}")