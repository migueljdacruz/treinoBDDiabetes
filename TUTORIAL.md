# Tutorial: como rodar e demonstrar o projeto

Este projeto usa o **Dagster** para:

1. **observar** a fonte de dados (a base de diabetes);
2. **baixar** a base;
3. **treinar** os modelos;
4. **salvar** os modelos treinados na pasta `modelos/`.

Tudo roda dentro do **Docker**: só é preciso ter o Docker instalado no computador.

---
### Passo extra (opcional): Criar o ambiente virtual (venv) e instalar dependências

Caso precise rodar ou editar os scripts Python fora do Docker, crie um ambiente virtual dentro da pasta do projeto:

#### No Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Parte 1: Preparar (antes da apresentação, uns 10 minutos)

### Passo 1: Abrir o terminal

Aperte **Ctrl + Alt + T**.

> No terminal, **Ctrl+V não cola**. Para colar, use **Ctrl+Shift+V** ou clique com o botão direito e escolha **Colar**. Depois de colar, aperte **Enter**.

### Passo 2: Conferir se o Docker funciona

```bash
docker compose version
docker ps
```

- Os dois comandos responderam sem erro → tudo certo, siga para o passo 3.
- Apareceu **`'compose' is not a docker command`** → troque `docker compose` por **`docker-compose`** (com hífen) em todos os comandos deste tutorial.
- Apareceu **`permission denied`** → o seu usuário não tem permissão para usar o Docker nesse computador. Peça ao professor ou ao técnico do laboratório para liberar (o usuário precisa estar no grupo `docker`).

### Passo 3: Baixar o projeto do GitHub

```bash
git clone https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
cd SEU_REPOSITORIO
ls
```

O `ls` deve mostrar `Dockerfile`, `docker-compose.yml`, `diabetes.csv`...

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
python3 -c '
with open("fonte/diabetes.csv", "a") as f:
    for i in range(500):
        glicose = 115 + (i % 15)
        imc = round(24.0 + (i % 4), 1)
        idade = 28 + (i % 8)
        f.write(f"1,{glicose},70,20,80,{imc},0.5,{idade},1\n")
'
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

## Parte 3: Desligar e limpar

Os arquivos de `modelos/` e `dados/` foram criados pelo Docker, então só o próprio Docker consegue apagá-los. Rode os comandos **nesta ordem**:

```bash
docker compose exec dagster sh -c "rm -rf /opt/dagster/app/modelos/* /opt/dagster/app/dados/*"
docker compose -f docker-compose.yml -f docker-compose.demo.yml down -v
cd ..
rm -rf SEU_REPOSITORIO
```

O primeiro comando apaga os arquivos gerados (por dentro do container), o segundo desliga o sistema e o último apaga a pasta do projeto do computador da faculdade.