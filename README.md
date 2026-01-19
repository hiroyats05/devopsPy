
> ⚠️ **This library is under active development and not production ready. Breaking changes may occur.**

# devopsPy

Automate the creation of CI/CD pipelines, Dockerfile, and docker-compose for Python projects, with local lint and test execution.

## Installation (development mode)

```bash
pip install -e .
```

## CLI Usage

```bash
devopspy init [python_version] [project_name]
```

You will be prompted to choose which files to generate:
- Dockerfile
- docker-compose.yml
- GitHub Actions pipeline

To run local checks:
```bash
devopspy run lint
devopspy run test
```

## What does it generate?

- **Dockerfile**: Production-ready, runs lint and tests at build, supports `.env` and dev/prod entrypoint.
- **docker-compose.yml**: Mounts your project, exposes port 8000, loads `.env`, runs `python app.py` by default.
- **GitHub Actions pipeline**: Lint and test steps for Python, or optionally a pipeline that builds and deploys Docker images(in tests).

## Requirements
- Python 3.7+
- [ruff](https://github.com/astral-sh/ruff) and [pytest](https://docs.pytest.org/) (installed automatically in the container)
- Docker (for Dockerfile/docker-compose usage)

## Example
```bash
devopspy init 3.11 myproject
# Answer the prompts to generate the files you want
devopspy run lint
devopspy run test
```
