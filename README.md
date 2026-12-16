# packagewarden

Coursework project for cloud application development that checks pypi packages & names for typosquatting
and known vulnerabilities, with a simple web UI on top.

## Folders

- app: FastAPI backend, database models and the REST API
- frontend: the static HTML/JS UI, served at /ui
- packagewarden: the checking logic (PyPI lookup, OSV lookup, typosquat compare)
- tests: pytest suite, runs fully offline
- terraform: AWS deploy (EC2 instance + elastic IP)
- .github: CI and deploy workflows

## Running the server

    uvicorn app.main:app --reload

## Running the tests

    pytest -vv tests/

The conftest stubs out the network calls, so no internet needed.

## Deployed URL

After terraform apply, check the public_ip output. It points straight at /ui/.