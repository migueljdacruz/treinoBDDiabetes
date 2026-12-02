# Tutorial: como rodar e demonstrar o projeto

Este projeto usa o **Dagster** para:

1. **observar** a fonte de dados (a base de diabetes);
2. **baixar** a base;
3. **treinar** os modelos;
4. **salvar** os modelos treinados na pasta `modelos/`.

Há duas formas de rodar:

- **Com Docker (Partes 1 a 3):** tudo roda dentro do Docker, sem precisar instalar Python. É a forma usada na apresentação.
- **Sem Docker, com venv (Parte 4):** instala o Python e as bibliotecas no próprio computador. Serve para rodar o app de previsão, os notebooks e o Dagster direto na máquina.

---

## Parte 1: Preparar (antes da apresentação, uns 10 minutos)

### Passo 1: Abrir o terminal

Aperte **Ctrl + Alt + T**.

> No terminal, **Ctrl+V não cola**. Para colar, use **Ctrl+Shift+V** ou clique com o botão direito e escolha **Colar**. Depois de colar, aperte **Enter**.

### Passo 2: Conferir se o Docker funciona

```bash
docker compose version
```

- Apareceu `Docker Compose version v2...` → tudo certo, siga para o passo 3.
- Apareceu **`permission denied`** → escreva **`sudo `** antes de **todos** os comandos `docker` deste tutorial. Ele vai pedir a senha do computador (ao digitar, a senha não aparece na tela, é normal).
- Apareceu **`'compose' is not a docker command`** → troque `docker compose` por **`docker-compose`** (com hífen) em todos os comandos.

### Passo 3: Baixar o projeto do GitHub

```bash
git clone https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
cd SEU_REPOSITORIO
ls
```

O `ls` deve mostrar `app.py`, `Dockerfile`, `docker-compose.yml`, `diabetes.csv`...

### Passo 4: Preparar a demonstração

Copie e cole este bloco **inteiro de uma vez** e aperte Enter:

```bash
mkdir -p fonte
cp diabetes.csv fonte/diabetes.csv
cat > docker-compose.demo.yml <<'FIM'
services:
  dagster:
    environment:
      DIABETES_FONTE: "/opt/dagster/app/fonte/diabetes.csv"
      INTERVALO_SENSOR_SEGUNDOS: "30"
    volumes:
      - ./fonte:/opt/dagster/app/fonte
FIM
```

Não aparece nada, e isso é normal. O bloco cria a pasta `fonte` com uma cópia da base de dados. Na demonstração, esse arquivo será alterado para mostrar que o sistema percebe a mudança sozinho.

### Passo 5: Ligar o sistema

```bash
docker compose -f docker-compose.yml -f docker-compose.demo.yml up -d --build
```

**Na primeira vez, demora alguns minutos**, porque ele baixa e instala tudo. Espere o terminal voltar a aceitar comandos. Perto do fim deve aparecer:

```
✔ Container dagster_diabetes  Started
```

### Passo 6: Esperar 1 minuto e conferir

```bash
ls modelos/versoes
```

Deve aparecer uma pasta com data e hora (ex.: `20261202_191530`). **Está pronto.**

Se aparecer `No such file or directory`, espere mais 1 minuto e rode de novo.

---

## Parte 2: Demonstração

### Demonstração 1: o sistema treinou sozinho

```bash
ls modelos/versoes
cat modelos/metricas.json
```

> *"Quando liguei o sistema, ele baixou a base de dados, treinou o modelo e salvou nesta pasta, tudo sozinho. Este arquivo mostra quando o modelo foi treinado e o resultado dele. Por exemplo, a acurácia de 0,708 quer dizer que ele acertou cerca de 71% dos pacientes de teste."*

### Demonstração 2: a tela do Dagster

Abra o navegador e acesse:

```
localhost:3000
```

Mostre estas três telas (os nomes dos menus podem variar um pouco conforme a versão):

1. **Assets (ou Catalog) → "Lineage" / "View global asset lineage":** 3 caixas ligadas por setas.
   > *"São as 3 etapas: baixar a base, treinar e salvar. Uma só começa quando a anterior termina."*
2. **Automation (ou Sensors) → `sensor_fonte_diabetes`:**
   > *"Este é o vigia. A cada 30 segundos ele olha a base de dados para ver se ela mudou."*
3. **Runs:** uma execução com status **Success**. Clique nela para mostrar as 3 etapas em verde.
   > *"Esta foi a execução que o vigia disparou."*

### Demonstração 3 (a mais importante): o sistema percebe que a base mudou

Acrescente um paciente novo no final da base:

```bash
echo "1,100,70,20,80,25.0,0.5,30,0" >> fonte/diabetes.csv
```

> *"Acabei de colocar um paciente novo na base. Eu não vou mandar treinar. Vamos esperar uns 30 segundos."*

Depois de 30 segundos:

```bash
ls modelos/versoes
```

Agora aparecem **duas pastas**, e em **Runs** no navegador aparece uma execução nova.

> *"O sistema percebeu sozinho que a base mudou, baixou de novo, treinou e salvou uma versão nova do modelo. A versão antiga continua guardada."*

Para provar que o paciente novo foi usado:

```bash
grep n_treino modelos/metricas.json
```

Deve aparecer `615`. Antes eram `614` pacientes de treino.

---

## Parte 3: Desligar

```bash
docker compose -f docker-compose.yml -f docker-compose.demo.yml down -v
```

Para apagar os arquivos gerados (vai pedir a senha, porque o Docker criou esses arquivos com permissão de administrador):

```bash
sudo rm -rf modelos dados fonte
```

---

## Parte 4: Rodar sem Docker (com venv)

O **venv** é uma pasta (`.venv`) com um Python separado só para este projeto. As bibliotecas instaladas nele não se misturam com o resto do computador.

### Passo 1: Conferir a versão do Python

O projeto precisa do **Python 3.11 ou mais novo** (foi testado com o **3.13**).

**Linux:**
```bash
python3 --version
```

**Windows (PowerShell):**
```powershell
py -0
```

No Windows, o `py -0` lista as versões instaladas. Use a **3.13** se ela aparecer; a 3.14 é nova demais para algumas bibliotecas. Se não tiver Python 3.11 ou mais novo, baixe em [python.org](https://www.python.org/downloads/) ou use o Docker (Partes 1 a 3).

### Passo 2: Criar o venv

Na pasta do projeto:

**Linux:**
```bash
python3 -m venv .venv
```

> Se aparecer `ensurepip is not available`, rode `sudo apt install python3-venv` e tente de novo.

**Windows (PowerShell):**
```powershell
py -3.13 -m venv .venv
```

### Passo 3: Ativar o venv

**Linux:**
```bash
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

> Se aparecer **"a execução de scripts foi desabilitada neste sistema"**, rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e ative de novo.

Quando o venv está ativo, o terminal mostra **`(.venv)`** no começo da linha. **Sempre ative o venv antes de usar os comandos abaixo**, toda vez que abrir um terminal novo.

### Passo 4: Instalar as bibliotecas

Com o venv ativo (Linux e Windows):

```bash
python -m pip install --upgrade pip
pip install -r requirements-dagster.txt
pip install -r requirements-notebooks.txt
```

| Arquivo | O que instala |
|---|---|
| `requirements.txt` | o básico: pandas, scikit-learn, joblib, streamlit (já incluído nos dois abaixo) |
| `requirements-dagster.txt` | o básico + Dagster |
| `requirements-notebooks.txt` | o básico + Jupyter (para abrir os `.ipynb`) |

Para conferir se instalou:
```bash
pip list
```

### Passo 5: Usar o projeto

Todos os comandos abaixo são executados na pasta do projeto, com o venv ativo.

**Treinar os modelos (sem Dagster):**
```bash
python treinar.py
```
Mostra as métricas na tela e salva os modelos em `modelos/`.

**Abrir o app de previsão:**
```bash
streamlit run app.py
```
Abre no navegador em `localhost:8501`. Preencha os dados de um paciente e clique em **Prever**. Para fechar, aperte **Ctrl+C** no terminal.

> O app precisa dos modelos em `modelos/`. Rode antes o `python treinar.py` ou o Dagster.

**Rodar o Dagster na própria máquina:**
```bash
dagster dev -m dagster_diabetes.definitions
```
Abre em `localhost:3000`. Em até 1 minuto o sensor dispara o treino. Para fechar, aperte **Ctrl+C**.

> Se o Docker estiver ligado, desligue-o antes (Parte 3), porque os dois usam a porta 3000.

**Abrir os notebooks:**
```bash
jupyter notebook
```
Abre no navegador. Clique em `T2_diabetes.ipynb`.

> O `pycaret_diabetes.ipynb` deve ser aberto no **Google Colab**: o PyCaret só funciona com Python 3.9 a 3.11.

### Passo 6: Desativar o venv

```bash
deactivate
```

---

## Partes 1 a 3 no Windows (PowerShell)

Os comandos do Docker são os mesmos, com três diferenças:

| Passo | Linux | Windows (PowerShell) |
|---|---|---|
| Passo 4 | bloco com `mkdir`, `cp` e `cat` | `mkdir fonte`, `copy diabetes.csv fonte\diabetes.csv` e criar o `docker-compose.demo.yml` num editor, com o conteúdo do bloco |
| Demonstração 3 | `echo "..." >> fonte/diabetes.csv` | `Add-Content fonte\diabetes.csv "1,100,70,20,80,25.0,0.5,30,0"` |
| Apagar arquivos | `sudo rm -rf modelos dados fonte` | `Remove-Item -Recurse -Force modelos, dados, fonte` |