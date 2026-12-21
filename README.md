# mini-rag

A minimal retrieval-augmented generation (RAG) backend built with FastAPI. You upload documents into a project, split them into chunks, embed the chunks into a vector index, and run semantic search over them.

## Status

| Capability | State |
| --- | --- |
| File upload (plain text, PDF) | Available |
| Chunking and storage in MongoDB | Available |
| Embedding and indexing in Qdrant | Available |
| Semantic search | Available |
| Answer generation from retrieved context | In progress: prompt templates (English, Arabic) and a controller method exist, but no endpoint exposes them yet |

## Stack

- Python 3.14, FastAPI, Uvicorn
- MongoDB (projects, assets, chunks)
- Qdrant in embedded mode (vectors, stored on local disk)
- OpenAI or Cohere for embeddings
- LangChain loaders and text splitter
- [uv](https://docs.astral.sh/uv/) for dependencies

## Configuration

Copy the example files and fill them in. Real `.env` files are ignored by git.

```bash
cp src/.env.example src/.env
cp docker/.env.example docker/.env
```

`src/.env` configures the application:

| Variable | Purpose |
| --- | --- |
| `APP_NAME`, `APP_VERSION` | Returned by the root endpoint |
| `FILE_ALLOWED_TYPES` | Accepted upload MIME types |
| `FILE_MAX_SIZE` | Upload limit in MB |
| `FILE_DEFAULT_CHUNK_SIZE` | Buffer size for saving uploads |
| `FILE_DEFAULT_OVERLAP_SIZE` | Fallback chunk overlap |
| `MONGODB_URL`, `MONGODB_DATABASE` | MongoDB connection |
| `EMBEDDING_BACKEND`, `GENERATION_BACKEND` | `OPENAI` or `COHERE` |
| `OPENAI_API_KEY`, `OPENAI_API_URL`, `COHERE_API_KEY` | Provider credentials. All three must be present, but unused ones may be empty |
| `EMBEDDING_MODEL_ID`, `EMBEDDING_MODEL_SIZE` | Embedding model and its vector size |
| `GENERATION_MODEL_ID` | Generation model |
| `INPUT_DEFAULT_MAX_CHARACTERS` | Cohere input is truncated to this length |
| `GENERATION_DEFAULT_MAX_TOKENS`, `GENERATION_DEFAULT_TEMPERATURE` | Generation defaults |
| `VECTOR_DB_BACKEND` | `QDRANT` |
| `VECTOR_DB_PATH` | Directory name under `src/assets/database` |
| `VECTOR_DB_DISTANCE_METHOD` | `cosine` or `dot` |

`docker/.env` sets the MongoDB root username and password.

## Run with Docker

```bash
cd docker
docker compose up -d --build
```

This starts the API on port 8000 and MongoDB on port 27017. Compose replaces `MONGODB_URL` with the address of the `mongodb` service, so use a password without URL-reserved characters such as `@`, `:` or `/`. Data is kept in the `mongodata` and `appdata` volumes.

## Run locally

Start MongoDB only, then run the API with uv:

```bash
cd docker
docker compose up -d mongodb
cd ..
uv sync
cd src
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Set `MONGODB_URL` in `src/.env` to `mongodb://<user>:<password>@localhost:27017`.

## API

Interactive documentation is served at `http://localhost:8000/docs`.

| Method | Path | Body | Purpose |
| --- | --- | --- | --- |
| GET | `/api/v1/` | | App name and version |
| POST | `/api/v1/data/upload/{project_id}` | multipart `file` | Upload a document |
| POST | `/api/v1/data/process/{project_id}` | `file_id?`, `chunk_size?` (100), `overlap_size?` (20), `do_reset?` | Split files into chunks |
| POST | `/api/v1/nlp/index/push/{project_id}` | `do_reset?` | Embed chunks and index them |
| GET | `/api/v1/nlp/index/info/{project_id}` | | Vector collection details |
| POST | `/api/v1/nlp/index/search/{project_id}` | `query`, `top_k?` (5) | Semantic search |

Projects are created on first use. `chunk_size` and `overlap_size` are in characters. The `file_id` accepted by `process` is the stored file name (`<random>_<original name>`), not the `file_id` returned by `upload`; omit it to process every file in the project.

### Example

```bash
curl -F "file=@notes.txt;type=text/plain" http://localhost:8000/api/v1/data/upload/demo

curl -H "Content-Type: application/json" -d '{"chunk_size": 500, "overlap_size": 50}' \
  http://localhost:8000/api/v1/data/process/demo

curl -H "Content-Type: application/json" -d '{}' \
  http://localhost:8000/api/v1/nlp/index/push/demo

curl -H "Content-Type: application/json" -d '{"query": "What are the notes about?", "top_k": 3}' \
  http://localhost:8000/api/v1/nlp/index/search/demo
```

## Project layout

```
docker/            Dockerfile and Compose file
src/
  main.py          App setup and lifespan
  routes/          HTTP endpoints and request schemas
  controllers/     Upload, processing and NLP logic
  models/          MongoDB models and schemas
  stores/llm/      LLM providers and prompt templates
  stores/vectordb/ Vector database providers
  helpers/         Settings
  assets/          Uploaded files and the Qdrant database (not committed)
```

## Known limitations

- Embedded Qdrant allows one process at a time, so run a single Uvicorn worker.
- `do_reset` on `index/push` does not clear an existing collection.
