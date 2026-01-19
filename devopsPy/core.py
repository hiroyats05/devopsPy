import os
import subprocess

class devopsPy:
    @staticmethod
    def config(dockerfile=True, docker_compose=True, ci_cd=True, python_version=None, project_name=None):
        # Gera arquivos conforme parâmetros
        if dockerfile:
            devopsPy._generate_dockerfile(python_version, project_name)
        if docker_compose:
            devopsPy._generate_docker_compose(python_version, project_name)
        if ci_cd:
            #if dockerfile and devopsPy._ask('You want generate pipeline CI/CD integrated with Dockerfile? (y/n) ') == 'y':
            #    devopsPy._generate_github_actions_with_docker(python_version, project_name)
            #else:
                devopsPy._generate_github_actions(python_version, project_name)

    @staticmethod
    def run(step):
        if step == "lint":
            subprocess.run(["ruff", "check", "."])
        elif step == "test":
            subprocess.run(["pytest"])
        else:
            print(f"Step desconhecido: {step}")

    @staticmethod
    def _ask(msg):
        return input(msg).strip().lower()

    @staticmethod
    def _generate_dockerfile(python_version, project_name=None):
        name = project_name or 'app'
        content = f"""FROM python:{python_version or '3.11'}-slim\n\n# Instala dependências de sistema (exemplo: build-essential, libpq-dev, curl)\nRUN apt-get update && apt-get install -y --no-install-recommends \\\n    build-essential libpq-dev curl && \\\n    rm -rf /var/lib/apt/lists/*\n\nWORKDIR /{name}\n\nCOPY . .\n\nRUN pip install --upgrade pip && pip install -r requirements.txt\n\nRUN pip install pytest ruff\n\n# use your desired port -> default is 8000\nEXPOSE 8000\n\n# make sure pytest and ruff are installed for testing and linting\nRUN pytest\nRUN ruff .\n\n# Copia o .env padrão se existir\nCOPY .env .env\n\n# Define ambiente (DEV por padrão, pode ser sobrescrito em produção)\nENV ENVIRONMENT=dev\n\n# Carrega variáveis do .env automaticamente ao iniciar o bash\nRUN echo 'if [ -f .env ]; then export $(grep -v "^#" .env | xargs); fi' >> /etc/bash.bashrc\n\n# Entrypoint: roda app.py automaticamente em produção, senão abre bash\nENTRYPOINT ["/bin/sh", "-c", "if [ \"$ENVIRONMENT\" = \"prod\" ]; then python app.py; else bash; fi"]\n"""
        with open("Dockerfile", "w") as f:
            f.write(content)

    @staticmethod
    def _generate_docker_compose(python_version, project_name=None):
        name = project_name or 'app'
        python_version = python_version or '3.11'
        project_root = os.path.abspath(os.getcwd())
        content = f"""version: '{python_version}'\nservices:\n  {name}:\n    build: .\n    volumes:\n      - {project_root}:/{name}\n    ports:\n      - "8000:8000"\n    env_file: .env\n    command: python app.py\n"""
        with open("docker-compose.yml", "w") as f:
            f.write(content)

    @staticmethod
    def _generate_github_actions(python_version, project_name=None):
        os.makedirs(".github/workflows", exist_ok=True)
        name = project_name or 'app'
        content = f"""name: CI\non: [push, pull_request]\njobs:\n  build:\n    runs-on: ubuntu-latest\n    env:\n      PROJECT_NAME: {name}\n    steps:\n      - uses: actions/checkout@v4\n      - name: Set up Python\n        uses: actions/setup-python@v5\n        with:\n          python-version: '{python_version or '3.11'}'\n      - name: Install dependencies\n        run: |\n          python -m pip install --upgrade pip\n          pip install ruff pytest\n          if [ -f requirements.txt ]; then pip install -r requirements.txt; fi\n      - name: Lint\n        run: ruff .\n      - name: Test\n        run: pytest\n"""
        with open(".github/workflows/pipeline.yml", "w") as f:
            f.write(content)

    @staticmethod
    def _generate_github_actions_with_docker(python_version, project_name=None):
        os.makedirs(".github/workflows", exist_ok=True)
        name = project_name or 'app'
        content = (
            f"name: CI with Docker\n"
            f"on: [push, pull_request]\n"
            f"jobs:\n"
            f"  build-and-deploy:\n"
            f"    runs-on: ubuntu-latest\n"
            f"    env:\n"
            f"      PROJECT_NAME: {name}\n"
            f"      IMAGE_NAME: ${{{{ secrets.DOCKER_IMAGE_NAME || '{name}' }}}}\n"
            f"      REGISTRY: ${{{{ secrets.DOCKER_REGISTRY || 'docker.io' }}}}\n"
            f"    steps:\n"
            f"      - uses: actions/checkout@v4\n"
            f"      - name: Set up QEMU\n"
            f"        uses: docker/setup-qemu-action@v3\n"
            f"      - name: Set up Docker Buildx\n"
            f"        uses: docker/setup-buildx-action@v3\n"
            f"      - name: Login to Docker Registry\n"
            f"        uses: docker/login-action@v3\n"
            f"        with:\n"
            f"          registry: ${{{{ env.REGISTRY }}}}\n"
            f"          username: ${{{{ secrets.DOCKER_USERNAME }}}}\n"
            f"          password: ${{{{ secrets.DOCKER_PASSWORD }}}}\n"
            f"      - name: Build and push Docker image\n"
            f"        uses: docker/build-push-action@v5\n"
            f"        with:\n"
            f"          context: .\n"
            f"          file: Dockerfile\n"
            f"          push: true\n"
            f"          tags: ${{{{ env.REGISTRY }}}}/${{{{ env.IMAGE_NAME }}}}:${{{{ github.sha }}}}\n"
            f"      - name: Deploy (exemplo via SSH)\n"
            f"        if: github.ref == 'refs/heads/main'\n"
            f"        uses: appleboy/ssh-action@v1\n"
            f"        with:\n"
            f"          host: ${{{{ secrets.SERVER_HOST }}}}\n"
            f"          username: ${{{{ secrets.SERVER_USER }}}}\n"
            f"          key: ${{{{ secrets.SERVER_SSH_KEY }}}}\n"
            f"          script: |\n"
            f"            docker pull ${{{{ env.REGISTRY }}}}/${{{{ env.IMAGE_NAME }}}}:${{{{ github.sha }}}}\n"
            f"            docker stop {name} || true\n"
            f"            docker rm {name} || true\n"
            f"            docker run -d --name {name} -p 80:8000 ${{{{ env.REGISTRY }}}}/${{{{ env.IMAGE_NAME }}}}:${{{{ github.sha }}}}\n"
        )
        with open(".github/workflows/pipeline.yml", "w") as f:
            f.write(content)
        
