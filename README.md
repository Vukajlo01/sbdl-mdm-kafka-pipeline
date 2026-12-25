# SBDL – MDM to Kafka Data Pipeline (PySpark)

A batch data pipeline built with **PySpark** that reads master data entities from **Hive** tables,
transforms them into a nested event format and publishes them to **Apache Kafka** for downstream systems.

## Background

A bank runs a Master Data Management (MDM) platform that holds the "golden copy" of business entities
(accounts, parties, addresses). Many downstream systems (BI, reporting, ML) need a local copy of this data,
but letting each of them pull from MDM directly does not scale.

The solution is to put **Kafka** in between: the MDM platform exports full daily snapshots into Hive
tables (partitioned by `load_date`), and this Spark job reads a given load date, prepares the entities
and publishes them to a Kafka topic, from which every downstream system can consume at its own pace.

```
MDM platform ──► Hive tables (daily full load, partitioned by load_date)
                      │
                      ▼
              SBDL Spark job (this repo)
                      │
                      ▼
                 Kafka topic ──► downstream systems
```

## What the job does

1. Takes the environment (`local`, `qa`, `prod`) and `load_date` as arguments
2. Reads **accounts**, **parties** and **party addresses** (Hive in QA/PROD, CSV test data locally),
   with configurable per-environment filters
3. Transforms each dataset into `INSERT` change records (`operation` / `newValue` / `oldValue`)
4. Joins parties with their addresses and aggregates them per account (`collect_list`)
5. Joins accounts with their party relations and wraps everything in an event envelope
   (event header with UUID, schema version and timestamp, keys and payload)
6. Serializes events to JSON and writes them to Kafka (key = contract identifier)

## Tech stack

- **PySpark / Spark SQL** – DataFrame transformations, nested structs and arrays, joins, broadcast hint
- **Hive** – source tables partitioned by `load_date`
- **Kafka** (Confluent Cloud, SASL_SSL) – target topic
- **pytest + chispa / `assertDataFrameEqual`** – unit tests for loaders and transformations
- **Nutter** – Databricks-style notebook test fixture
- **Jenkins** – CI/CD pipeline (build → test → package → release to QA / deploy to PROD)
- **Faker** – synthetic test data generation (`lib/DataGen.py`)

## Project structure

```
conf/
  sbdl.conf               # per-environment app config (Hive DB, filters, Kafka settings)
  spark.conf              # per-environment Spark config (executors, cores, memory, shuffle partitions)
  secrets.conf.example    # template for Kafka credentials (real secrets.conf is git-ignored)
lib/
  ConfigLoader.py         # reads app / Spark config for the given environment
  DataLoader.py           # reads source data from Hive or local CSV with explicit schemas
  Transformations.py      # all business transformations
  Utils.py                # Spark session factory
  DataGen.py              # synthetic data generator
  logger.py               # Log4j wrapper
main.py                   # job entry point
sbdl_submit.sh            # spark-submit command for YARN cluster mode
Jenkinsfile               # CI/CD pipeline
test_pytest_sbdl.py       # unit tests
test_data/                # sample input data and expected results
```

## Resource sizing

Cluster configuration for QA/PROD is defined in `conf/spark.conf`:
20 executors × 5 cores × 10 GB memory (+1 GB overhead), 800 shuffle partitions;
driver with 2 cores and 3 GB memory (`sbdl_submit.sh`).

## Running locally

```bash
pipenv sync
pipenv run pytest                 # run unit tests

cp conf/secrets.conf.example conf/secrets.conf   # add your Kafka credentials
pipenv run python main.py local 2022-08-02
```

Kafka credentials can also be supplied via the `KAFKA_API_KEY` and `KAFKA_API_SECRET` environment variables.
