# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href= "https://www.fiap.com.br/"><img src="assets/branding/logo-fiap.png" alt="FIAP - Faculdade de Informática e Administração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# FarmTech Platform - Simple Agricultural Management System

## Members:
- Vinicius Salvador RM567159

### Tutor
- Sabrina Otoni

## Professors:
### Coordinator
- André Godoi Chiovato

## Description

FarmTech Platform is an integrated agricultural management platform built with Streamlit, consolidating simple functionality from previous phases of the FIAP FarmTech project.

The purpose is to demonstrate a modular and integrated architecture, where each module is responsible for a specific aspect of farm management, but all of them work together to provide a unified view and actionable insights for farmers. The focus of the project is data integration and visualization with Streamlit.

## Integrated modules

- Farm management for crops and plots.
- Operational monitoring of sensors and irrigation.
- Climate and soil analysis.
- Productivity analytics and integrated indicators.
- Crop yield prediction with Machine Learning.
- Alert system with local history and publishing through AWS SNS.

## Architecture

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

## Integration between modules

- Climate data feeds the irrigation recommendation engine.
- Irrigation and soil conditions impact productivity indicators.
- Historical productivity feeds the predictive model.
- Events from each module generate centralized, auditable alerts.

## Project data

The data used by the platform is generated locally by a script and saved to the `data/` folder:

- `data/farm_management.csv`
- `data/crop_yield.csv`
- `data/sensor_stream.csv`

Generation script:

```bash
poetry run python scripts/generate_data.py
```

## AWS SNS alert system

The platform supports sending alerts to AWS SNS (email and optionally SMS) and logs every event in a local SQLite database.

Expected variables in `.env`:

- `AWS_REGION`
- `AWS_SNS_TOPIC_ARN`
- `ALERT_EMAIL`
- `ALERT_SMS`
- `ENABLE_AWS_SNS`

When `ENABLE_AWS_SNS=true`, the bootstrap process attempts to ensure the configured email/SMS subscriptions exist.

## Running the project

1. Install dependencies:

```bash
poetry install
```

2. Configure environment variables (optional, needed for SNS):

```bash
copy .env.example .env
```

3. Generate the local data:

```bash
poetry run python scripts/generate_data.py
```

4. Run the dashboard:

```bash
poetry run streamlit run src/app.py
```

## Notes

- If SNS is disabled (`ENABLE_AWS_SNS=false`), alerts are still logged and shown on the dashboard.
- To receive alerts by email/SMS, confirm the subscription sent by SNS.

## License

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">FIAP GIT MODEL</a> by <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> is licensed under <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
