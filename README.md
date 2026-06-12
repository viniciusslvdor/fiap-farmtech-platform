# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href= "https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Administração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# FarmTech Platform - Sistema Simples para Gestão Agrícola

## Grupo de Desenvolvimento

## Integrantes:
- Vinicius Salvador RM567159

### Tutor(a)
- Sabrina Otoni

## Professores:
### Coordenador(a)
- André Godoi Chiovato

## Descrição

Plataforma integrada de gestão agrícola desenvolvida em Streamlit, consolidando funcionalidades bem simples das fases anteriores do projeto FIAP FarmTech.

O próposito é demonstrar uma arquitetura modular e integrada, onde cada módulo é responsável por um aspecto específico da gestão agrícola, mas todos colaboram para fornecer uma visão unificada e insights acionáveis para os agricultores. O foco do projeto é a integração e visualização dos dados com Streamlit.

## Módulos integrados

- Gestão agrícola de culturas e talhões.
- Monitoramento operacional de sensores e irrigação.
- Análises climáticas e de solo.
- Analítica de produtividade e indicadores integrados.
- Predições de rendimento agrícola com Machine Learning.
- Sistema de alertas com histórico local e publicação via AWS SNS.

## Arquitetura

```text
src/
├── app.py
├── core/
├── database/
├── services/
├── modules/
│   ├── farm_management/
│   ├── climate/
│   ├── irrigation/
│   ├── harvest/
│   ├── analytics/
│   └── predictions/
├── repositories/
├── models/
└── config/
```

## Integração entre módulos

- Dados climáticos alimentam o motor de recomendação de irrigação.
- Irrigação e solo impactam os indicadores de produtividade.
- Produtividade histórica alimenta o modelo preditivo.
- Eventos dos módulos geram alertas centralizados e histórico auditável.

## Dados do projeto

Os dados usados pela plataforma são gerados localmente por script e salvos na pasta `data/`:

- `data/farm_management.csv`
- `data/crop_yield.csv`
- `data/sensor_stream.csv`

Script de geração:

```bash
poetry run python scripts/generate_data.py
```

## Sistema de alertas AWS SNS

A plataforma suporta envio de alertas para AWS SNS (e-mail e opcionalmente SMS) e registra cada evento em banco SQLite local.

Variáveis esperadas no `.env`:

- `AWS_REGION`
- `AWS_SNS_TOPIC_ARN`
- `ALERT_EMAIL`
- `ALERT_SMS`
- `ENABLE_AWS_SNS`

Quando `ENABLE_AWS_SNS=true`, o bootstrap tenta garantir inscrições de e-mail/SMS configuradas.

## Execução

1. Instale dependências:

```bash
poetry install
```

2. Configure variáveis de ambiente (opcional para SNS):

```bash
copy .env.example .env
```

3. Gere a base de dados local:

```bash
poetry run python scripts/generate_data.py
```

4. Execute a dashboard:

```bash
poetry run streamlit run src/app.py
```

## Observações

- Se SNS estiver desativado (`ENABLE_AWS_SNS=false`), os alertas continuam sendo registrados e exibidos na dashboard.
- Para recebimento por e-mail/SMS, confirme a inscrição enviada pelo SNS.


## Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
