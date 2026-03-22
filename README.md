# 🏦 End-to-End Banking Data Pipeline

**Built by:** Akanksha | Data Engineer
**Live Dashboard:** https://banking-dashboard-990525185667.us-central1.run.app
**GitHub:** https://github.com/Rasaputh/banking-pipeline

## 📌 Project Overview

Real-time banking data pipeline capturing every INSERT, UPDATE and DELETE from PostgreSQL flowing through Kafka, Airflow, MinIO, Snowflake, dbt and served on a live AI-powered Streamlit dashboard!

## 🏗️ Architecture

![Banking Pipeline Architecture](architecture.svg)

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| PostgreSQL | Source banking database |
| Debezium | CDC — reads WAL log |
| Apache Kafka | Event streaming — 3 topics |
| Apache Airflow | Pipeline orchestration — 4 tasks |
| MinIO | Local S3 JSON storage |
| Snowflake | Cloud data warehouse |
| dbt | Bronze → Silver → Gold |
| Snowflake Cortex AI | Free AI — llama3-70b |
| Streamlit | 5 page dashboard |
| Docker | All services containerized |
| GitHub Actions | CI/CD auto dbt tests |
| Google Cloud Run | Public URL 24/7 |

## 📊 Data

- 120 customers
- 120 accounts
- 600 transactions

## 🚀 Quick Start
```bash
git clone https://github.com/Rasaputh/banking-pipeline.git
cd banking-pipeline/docker
docker-compose up -d
```

## 👩‍💻 Author

**Akanksha** | Data Engineer
