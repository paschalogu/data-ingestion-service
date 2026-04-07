# Data Ingestion Service

A containerised Python service that fetches users from an external API, filters them, and stores them in a Postgres database.

## Prerequisite:

- Machine running Linux/UNIX Ubuntu 22.04 and/or above.
- Docker and Docker Compose are installed on the machine. If not installed, they can be installed with the commands below:

```bash
sudo apt update && sudo apt upgrade -y
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER
```

Run below command to ensure docker compose is properly installed:
```
docker compose version
```
The response will show below:


## Assumptions:

- The external API returns a JSON array with at minimum id, name, email fields per user
- Letter M in the instruction is not case sensitive; hence, names starting with the small letter 'm' are also filtered.

## Architecture

Visualized hierarchical structure of the ingestion service:

```
data-ingestion-service/
├── docker-compose.yml        orchestrates app + db services
├── Dockerfile                builds the app container
├── requirements.txt          Python dependencies
├── .env.example              documents all environment variables
├── .gitignore                tells git the files to ignore
└── app/
    ├── main.py               entry point — orchestrates the pipeline
    ├── fetcher.py            HTTP retrieval, filtering, output formatting
    ├── db.py                 Postgres connection, schema creation, upsert
    ├── retry.py              exponential backoff decorators
    └── logger.py             shared structured logger
```

Data flow: `main.py` → `fetcher.py` (GET → filter → print) → `db.py` 

### Considerations:

1. Libraries in the `requirements.txt` are pinned to specific versions to ensure consistent, reproducible installs across all environments.
2. `.env` file is used to manage environment variables, although default values have been provided. 

## Setup

```bash
git clone https://github.com/paschalogu/data-ingestion-service.git
cd data-ingestion-service/
```

Start the service:

```bash
docker compose up --build
```

## Troubleshooting

Inspect the database to confirm everything is working fine:

Check app logs:

```bash
docker compose logs app
```


```bash
docker compose exec db psql -U ingestion_user -d ingestion_db -c "SELECT * FROM users;"
```

To clear data and start fresh:

```bash
docker compose down -v
```


## Generic Questions

### 1. What is the difference between a process and a thread?

A **process** is an independent program in execution with its own dedicated memory space. The operating system isolates processes from each other; one process cannot directly access another's memory, which makes them safe but expensive to create and switch between.

While a **thread** is a unit of execution that lives inside a process. All threads within a process share the same memory space, which makes communication between them fast and cheap but also risky, since a bug in one thread can corrupt shared state and bring down the whole process.

### 2. What is the difference between TCP and UDP?

TCP (Transmission Control Protocol) is a connection-oriented protocol. Before any data is sent between server and client, a handshake establishes a connection. TCP guarantees that packets arrive, arrive in order, and are retransmitted if lost. This reliability comes at the cost of latency and overhead.

UDP (User Datagram Protocol) is connectionless. Packets are fired and forgotten, and there is no acknowledgement, no ordering guarantee, and no retransmission. This makes UDP significantly faster and lighter.

TCP is the right choice when correctness matters: HTTP, databases, and file transfers. UDP is preferred when speed matters more than perfection: video streaming, online gaming, DNS lookups e.t.c, where a dropped packet is better than a delayed one.

### 3. What problem does Docker Compose solve?

Running a modern application typically requires multiple services: a database, a backend, maybe a cache or a queue. Without Docker Compose, a developer would have to start each service manually, manage their startup order, configure how they talk to each other, and remember to clean up one after the other when done.

Docker Compose solves this by letting you describe your entire stack in a single `docker-compose.yml` file. This file contains what services exist, how they're built, what environment they need, and how they depend on each other.

From there, `docker compose up` brings the whole stack to life in one command, and `docker compose down` tears it all down.

It solves the problem of "it works on my machine" and a consistent, reproducible environment that any developer or CI system can spin up identically.

### 4. What is the difference between logs, metrics, and traces?

Logs, metrics, and traces are the three pillars of observability, and each answers a different question:

**Logs** are timestamped records of discrete events — something happened, here is what it was. They are the most detailed and human-readable signal: `[ERROR] Failed to connect to database`. Logs are ideal for debugging a specific incident.

**Metrics** are numeric measurements tracked over time — how much, how many, how fast. CPU usage, request rate, error percentage, and queue depth. Metrics are ideal for alerting: "Error rate exceeded 5% for 3 minutes".

**Traces** track a single request as it flows through multiple services — a distributed breadcrumb trail. A trace shows that a user's checkout request spent 12ms in the API gateway, 340ms waiting on the payments service, and 8ms writing to the database. Traces are important in microservice architectures where a single slow dependency can be hard to pinpoint from logs or metrics alone.

### 5. What is idempotency and why is it important?

An operation is idempotent if running it once produces exactly the same result as running it ten times. The outcome is the same regardless of how many times it is applied.

It matters because in distributed systems, failure is normal. A network timeout doesn't tell you whether your request succeeded or not, so the safe thing to do is retry. If your operation is idempotent, retrying is always safe. If it isn't, you risk double-charging a customer, sending a notification twice, or inserting duplicate rows.

In this project, `INSERT ... ON CONFLICT (id) DO NOTHING` in `app/db.py` makes our upsert idempotent — running the ingestion service multiple times will never create duplicate users. This is deliberate.

### 6. You need to deploy a change to production — what steps do you take?

Below are steps I take to deploy to production:

1. **Branch and PR:** the change lives in a feature branch and goes through a pull request. A second pair of eyes reviews it before anything moves forward.
2. **CI runs automatically:** tests, linting, and a build check run on every push. The PR cannot be merged if CI is red.
3. **Merge to main:** once approved and green, the branch is merged. Main is always in a deployable state.
4. **Deploy to staging:** the change is deployed to a staging environment that mirrors production. Tests and any manual verification happen here.
5. **Deploy to production:** using a strategy that limits blast radius: a rolling deploy, blue/green switch, or canary release depending on risk level.
6. **Monitor:** watch error rates, latency, and logs for the first 10–30 minutes post-deploy. Dashboards and alerts should already be in place before deployment.
7. **Rollback if needed:** if something goes wrong, roll back immediately and investigate. A fast rollback is more valuable than a hotfix under pressure.

The goal for me is to only deploy tested changes and also have a way to roll back if needed.
