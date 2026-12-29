# DebugMind Architecture

Status: Day 1. Only the frontend, health endpoint and database exist.
Everything else below is planned.

## Data flow

```text
React UI -> FastAPI -> PostgreSQL + pgvector
               |
     Investigation service
       1. Stack trace parser
       2. Error classifier
       3. Repository analyzer
       4. Code and incident retrieval
       5. Root cause ranker
       6. LLM diagnosis

On request:
       7. Patch generator
       8. Test runner (isolated Docker container)
```

## Backend modules (backend/app)

| Module | Responsibility |
|---|---|
| api | HTTP routes |
| core | Settings |
| database, models | Connection and tables |
| schemas | Typed inputs and outputs |
| services | Investigation orchestration |
| parsers | Stack traces |
| repository_analyzer | Python source parsing |
| ml | Classifier and ranker |
| retrieval | Code and incident search |
| diagnosis | LLM providers and prompts |
| patching | Patch proposals |
| validation | Isolated test runs |

## Rules

- Never execute uploaded code on the application server.
- Never modify the original upload.
- Repository content is untrusted, including when sent to an LLM.
- Ranking scores are not probabilities.
