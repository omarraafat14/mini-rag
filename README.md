# mini-rag

A minimal retrieval-augmented generation (RAG) project. This guide covers a basic local installation; use the commands and configuration that match the project files in this repository.

## Prerequisites

- Git
- Python 3.10 or newer
- A model-provider API key, if using a hosted language model

## Installation

Clone the repository and move into its directory:

```bash
git clone <repository-url>
cd mini-rag
```

Create and activate a virtual environment:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies using the dependency manifest present in the project. For a `requirements.txt` file:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the repository uses another package manager, install from its project configuration or lockfile instead.

## Configuration

If an example environment file is provided, copy it to `.env` and set the required values, such as API credentials. Do not commit secrets or your local `.env` file.

## Run

Refer to the project entry point or examples to start the application. A Python module can typically be run with:

```bash
python -m <module_name>
```

## RAG workflow

A typical workflow ingests documents, splits them into chunks, indexes embeddings, retrieves relevant context for a query, and supplies that context to a language model. Consult the project source and examples for supported formats and exact commands.

## Troubleshooting

- Make sure the virtual environment is active.
- Check that your Python version and installed dependencies meet the project requirements.
- Confirm that all required environment variables are configured.


## Run FastAPI server
```bash
$ uvicorn main:app --reload --host 0.0.0.0 --port 8000
```