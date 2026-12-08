# MotoGP Data Lab

Uma plataforma de análise do campeonato que coleta resultados históricos, compara pilotos e equipes, identifica padrões e tenta prever o desempenho nas próximas corridas.

**Big Data · MongoDB · Séries temporais · Estatística · Machine learning**

## Objetivos

- Construir um pipeline de coleta e armazenamento de dados históricos da MotoGP.
- Analisar o desempenho de pilotos e equipes em diferentes sessões e circuitos.
- Identificar padrões, consistência e relações entre qualificação e resultado final.
- Desenvolver modelos estatísticos e de machine learning para estimar pontos ou posições.
- Aplicar conceitos de engenharia de dados, análise de dados e sistemas distribuídos.

### Perguntas de pesquisa

- Qual piloto é mais consistente, independentemente das vitórias?
- Quanto a posição na qualificação influencia o resultado?
- Quais pilotos têm melhor desempenho em determinados circuitos?
- É possível prever pontos ou posições usando os resultados anteriores?

## Tecnologias

| Tecnologia | Utilização |
|---|---|
| Python | Coleta, transformação e análise dos dados |
| REST API + `requests` | Obtenção dos dados históricos |
| MongoDB | Armazenamento dos documentos coletados |
| Docker + Docker Compose | Execução e gerenciamento do MongoDB |
| `pymongo` | Comunicação entre Python e MongoDB |
| Pandas | Limpeza, transformação e análise tabular |
| Jupyter Notebook | Análise exploratória e experimentos |
| Matplotlib / Seaborn | Visualização dos resultados |
| Scikit-learn | Modelos preditivos e avaliação |
| Git + GitHub | Versionamento, documentação e reprodutibilidade |

### Fonte de dados

A coleta utiliza a API comunitária documentada do MotoGP PulseLive:

- **Base URL:** `https://api.motogp.pulselive.com/motogp/v1` (e `/motogp/v2` para a classificação do campeonato)
- **Documentação comunitária:** [MotoGP-API — GitHub](https://github.com/robschmitt/MotoGP-API)

Endpoints utilizados:

| Endpoint | Conteúdo | Coleção |
|---|---|---|
| `GET v1/results/seasons` | temporadas disponíveis | (consulta) |
| `GET v1/results/categories?seasonUuid=` | categorias de uma temporada | (consulta) |
| `GET v1/results/events?seasonUuid=&isFinished=true` | eventos já realizados | `events` |
| `GET v1/results/sessions?eventUuid=&categoryUuid=` | sessões de um evento e categoria | `sessions` |
| `GET v1/results/session/{session_id}/classification` | classificação de uma sessão | `classification` |
| `GET v1/results/event/{event_id}/category/{category_id}/grid` | grid de largada | `grid` |
| `GET v2/results/world-standings?season=&category=&type=rider` | classificação do campeonato de pilotos | `standings` |
| `GET v1/teams?categoryUuid=&seasonYear=` | equipes | `teams` |
| `GET v1/riders/{rider_id}` | perfil do piloto | `riders` |

O cliente aplica um intervalo mínimo entre requisições (throttling) e até 3 tentativas com backoff para erros 429 e 5xx.

> **Nota:** trata-se de uma API comunitariamente documentada, não de um contrato público oficial garantido. Os endpoints e formatos podem mudar: em 12/2026, o `v1/results/standings` passou a responder `410 Gone` e a coleta migrou para o `v2/results/world-standings` (ver `docs/data_model.md`). A coleta deve respeitar as condições de acesso e evitar requisições excessivas.

## Arquitetura

```text
MotoGP PulseLive API
        |
        v
 Python — requests
        |
        v
 Ingestão (main.py collect)
        |
        v
 MongoDB — Docker  ──>  Validação (main.py validate)
        |                    |
        |                    v
        |           docs/data_quality_report.md
        v
 Pandas / Jupyter
        |
        v
 Estatística e visualização
        |
        v
 Machine learning
```

## Estrutura do projeto

```text
motogp-data-lab/
├── docker-compose.yaml
├── docker/
│   └── python.Dockerfile
├── .env.example
├── .dockerignore
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
├── README.md
├── src/
│   ├── __init__.py
│   └── motogp_data_lab/
│       ├── __init__.py
│       ├── config.py
│       ├── api_client.py
│       ├── storage.py
│       ├── ingestion.py
│       ├── validation.py
│       ├── report.py
│       └── main.py
├── tests/
│   ├── test_api_client.py
│   ├── test_ingestion.py
│   ├── test_main.py
│   └── test_storage.py
├── docs/
│   ├── data_model.md
│   └── data_quality_report.md
└── notebooks/        (planejado)
```

- `docker-compose.yaml`: serviços `mongodb` (com autenticação e healthcheck) e `ingestion`.
- `docker/python.Dockerfile`: imagem que executa o pipeline de ingestão.
- `.env.example`: modelo das variáveis de ambiente; o `.env` real fica fora do Git.
- `config.py`: lê as variáveis de ambiente (`MONGO_URI`, `MONGO_DB`, `LOG_LEVEL`).
- `api_client.py`: centraliza as requisições HTTP à API, com retry, throttling, logs e uma função por endpoint.
- `storage.py`: gerencia a conexão e as operações no MongoDB: upsert idempotente pelo `id` da API, criação dos índices e registro de cada execução na coleção `ingestion_runs` (status, duração, contagens e número de requisições).
- `ingestion.py`: coordena a coleta de uma temporada e categoria (eventos, sessões, classificações, grid, standings, equipes e pilotos). Sessões que já têm classificação são puladas, a menos que se use `--force`.
- `validation.py`: 17 regras de qualidade dos dados (unicidade, integridade referencial, completude, validade e consistência).
- `report.py`: gera o relatório de qualidade em Markdown, com as falhas já investigadas e explicadas.
- `main.py`: ponto de entrada, com os comandos `collect` (padrão) e `validate`.
- `tests/`: testes automatizados com pytest (API e MongoDB simulados).
- `docs/data_model.md`: modelo de dados (coleções, campos, identificadores e relacionamentos).
- `docs/data_quality_report.md`: último relatório de qualidade gerado pelo `validate`.
- `notebooks/`: análises exploratórias e experimentos estatísticos.

## Dados coletados

**Escopo atual:** temporadas 2002–2026 (era MotoGP), com todas as categorias de cada época:

| Categoria | Temporadas |
|---|---|
| MotoGP | 2002–2026 |
| 250cc | 2002–2009 |
| 125cc | 2002–2011 |
| Moto2 | 2010–2026 |
| Moto3 | 2012–2026 |
| MotoE | 2019–2025 |

| Coleção | Documentos |
|---|---|
| `classification` | 205.695 |
| `grid` | 36.828 |
| `sessions` | 8.899 |
| `standings` | 2.574 |
| `teams` | 1.251 |
| `riders` | 882 |
| `events` | 454 |

Cerca de 317 MB de dados (77 MB em disco, com compressão). Cada temporada × categoria leva ~1 minuto de coleta (~200 requisições). A validação mais recente (08/12/2026) não tem falhas desconhecidas: os casos fora do padrão foram investigados e são dados reais da API (ver `docs/data_quality_report.md`). As particularidades de cada época estão em `docs/data_model.md`.

**Próximo passo:** análise exploratória (etapa 3).

## Plano de desenvolvimento

### 1. Validar a coleta inicial

**Status:** concluída. 17 regras de qualidade, executadas com `validate`, que gera o relatório em `docs/data_quality_report.md`.

- Confirmar os documentos nas coleções `events`, `sessions` e `classification`.
- Verificar quantidades, campos ausentes e relacionamentos entre documentos.
- Executar novamente a coleta e confirmar que não são criadas duplicatas.
- Criar um script de validação e registrar os resultados.

**Resultado esperado:** uma coleta reproduzível e dados cuja integridade pode ser verificada.

### 2. Consolidar o modelo de dados

**Status:** concluída. Modelo documentado em `docs/data_model.md`, índices criados pelo pipeline, retry com backoff e registro das execuções em `ingestion_runs`.

- Documentar o esquema das coleções e os identificadores utilizados.
- Definir índices para consultas frequentes.
- Validar referências entre eventos, sessões e classificações.
- Tratar erros HTTP, timeouts, registros de execução e tentativas de recuperação.

**Resultado esperado:** uma base MongoDB consistente, documentada e preparada para consultas.

### 3. Realizar análise exploratória

**Status:** não iniciada.

- Transformar os documentos em DataFrames com Pandas.
- Limpar e normalizar tempos, posições e valores ausentes.
- Calcular estatísticas de desempenho e consistência.
- Criar gráficos comparativos entre pilotos, sessões e equipes.

**Resultado esperado:** um conjunto de análises documentadas, com conclusões e limitações.

### 4. Expandir a coleta histórica

**Status:** concluída para 2002–2026, todas as categorias de cada época. Novas temporadas entram com a mesma coleta.

- Expandir do GP da Tailândia para os demais eventos de 2025.
- Avaliar a inclusão de outras temporadas e categorias.
- Medir o volume de dados, o tempo de execução e a frequência de falhas.
- Garantir que a coleta pode ser retomada sem duplicar os dados já armazenados.

**Resultado esperado:** uma base histórica que permita comparações entre circuitos e temporadas.

### 5. Desenvolver modelos preditivos

- Definir uma variável-alvo, como pontos ou posição final.
- Construir atributos com dados disponíveis antes da corrida.
- Estabelecer uma referência simples para comparação.
- Treinar e avaliar modelos com Scikit-learn.
- Separar treino e teste respeitando a ordem temporal, evitando vazamento de informação.

**Resultado esperado:** experimentos reproduzíveis, com métricas, comparação de modelos e limitações documentadas.

## Ambiente de desenvolvimento

Requisitos: Python 3.12 ou compatível com as dependências, Docker Engine e Docker Compose.

### Preparação

Criar e ativar um ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

Iniciar o MongoDB:

```bash
docker compose up -d
docker compose ps
```

Copiar o `.env.example` para `.env` e preencher as credenciais do MongoDB:

```bash
cp .env.example .env
```

### Coleta

O pipeline roda a partir da raiz do repositório, como módulo:

```bash
# temporada 2025 da MotoGP (padrão)
python -m src.motogp_data_lab.main

# outra temporada e categoria (nome sem o ™)
python -m src.motogp_data_lab.main --season 2024 --category Moto2

# só um evento, pelo short_name
python -m src.motogp_data_lab.main --season 2025 --category MotoGP --event THA

# coletar de novo sessões que já têm classificação
python -m src.motogp_data_lab.main --season 2025 --category MotoGP --force
```

| Argumento | Padrão | Descrição |
|---|---|---|
| `--season` | `2025` | ano da temporada |
| `--category` | `MotoGP` | nome da categoria sem o ™ (`MotoGP`, `Moto2`, `Moto3`, `MotoE`, `250cc`, `125cc`…) |
| `--event` | todos | `short_name` do evento (ex.: `THA`) |
| `--force` | desligado | sobrescreve sessões já coletadas |

A coleta é idempotente: executá-la de novo não duplica documentos. Para várias temporadas e categorias, um laço no shell, guardando um log por execução:

```bash
mkdir -p logs   # a pasta logs/ fica fora do Git
for c in MotoGP Moto2 Moto3 MotoE; do
  python -m src.motogp_data_lab.main --season 2024 --category $c 2>&1 | tee logs/2024_${c,,}.log
done
```

### Validação

Executa as regras de qualidade sobre a base inteira e grava o relatório em `docs/data_quality_report.md`:

```bash
python -m src.motogp_data_lab.main validate
```

No relatório, ✅ indica regra sem falhas, `%` uma métrica de completude, `!` falhas investigadas e explicadas, e `x` falhas desconhecidas, que precisam ser investigadas.

### Testes e utilitários

Para executar os testes automatizados:

```bash
pytest -v
```

### MongoDB

Para consultar os logs do MongoDB:

```bash
docker compose logs mongodb
```

Para acessar o mongosh do MongoDB (a última execução da coleta fica em `db.ingestion_runs.find().sort({started_at: -1}).limit(1)`):

```bash
docker compose exec mongodb sh -c 'mongosh -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin motogp'
```

Para fazer o dump do principal (motogp-mongodb) para um arquivo fora dos repositórios:
```bash
mkdir -p ~/motogp-dumps

docker exec motogp-mongodb sh -c 'mongodump \
  --username "$MONGO_INITDB_ROOT_USERNAME" --password "$MONGO_INITDB_ROOT_PASSWORD" \
  --authenticationDatabase admin --db motogp --archive --gzip' \
  > ~/motogp-dumps/motogp-$(date +%F).archive.gz
```

Para fazer o restore no clone (motogp-bigdata-mongodb): 
```bash
docker exec -i motogp-bigdata-mongodb sh -c 'mongorestore \
  --username "$MONGO_INITDB_ROOT_USERNAME" --password "$MONGO_INITDB_ROOT_PASSWORD" \
  --authenticationDatabase admin --drop --archive --gzip' \
  < ~/motogp-dumps/motogp-$(date +%F).archive.gz
```

Confira se as contagens estão iguais em ambos: 
```bash
for c in motogp-mongodb motogp-bigdata-mongodb; do
  docker exec $c sh -c 'mongosh --quiet -u "$MONGO_INITDB_ROOT_USERNAME" -p "$MONGO_INITDB_ROOT_PASSWORD" \
    --authenticationDatabase admin motogp --eval "db.classification.countDocuments()"'
done
```

### Dependências Python

As dependências ficam em dois arquivos, todas com versão fixada:

| Arquivo | Uso | Conteúdo |
|---|---|---|
| `requirements.txt` | Execução do pipeline (inclusive na imagem Docker) | `requests`, `urllib3`, `pymongo`, `python-dotenv` |
| `requirements-dev.txt` | Desenvolvimento local | Inclui o `requirements.txt` (`-r`) e acrescenta `pytest` |

A imagem Docker instala apenas o `requirements.txt`, então as ferramentas de desenvolvimento não entram nela.

Pandas, Jupyter, bibliotecas de visualização e Scikit-learn serão adicionados quando as respectivas etapas forem iniciadas.

## Critérios de evolução

O projeto avança quando cada etapa produz resultados verificáveis:

1. Dados coletados e validados.
2. Armazenamento idempotente e consultas documentadas.
3. Análises exploratórias reproduzíveis.
4. Dataset histórico ampliado e consistente.
5. Modelos preditivos avaliados com métricas adequadas.

**Objetivo final:** transformar resultados históricos da MotoGP em uma base de dados analítica capaz de explicar padrões de desempenho e avaliar, de forma fundamentada, até que ponto é possível prever resultados futuros.
