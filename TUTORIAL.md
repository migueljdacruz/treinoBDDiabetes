# Tutorial: como rodar e demonstrar o projeto (Linux, pelo terminal)

Este projeto usa o **Dagster** para:

1. **observar** a fonte de dados (a base de diabetes);
2. **baixar** a base;
3. **treinar** os modelos;
4. **salvar** os modelos treinados na pasta `modelos/`.

Tudo roda dentro do **Docker**, sem precisar instalar Python no computador.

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

> *"Quando liguei o sistema, ele baixou a base de dados, treinou o modelo e salvou nesta pasta, tudo sozinho.