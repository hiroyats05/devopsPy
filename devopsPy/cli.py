import click
from .core import devopsPy

@click.group()
def main():
    """devopsPy CLI"""
    pass

@main.command()
@click.argument('param1', required=False)
@click.argument('param2', required=False)
def init(param1, param2):
    """Inicializa o projeto devopsPy."""
    python_version = None
    project_name = None
    def is_version(val):
        try:
            float(val)
            return True
        except (TypeError, ValueError):
            return False
    # Detecta tipos
    if param1 and param2:
        if is_version(param1):
            python_version = param1
            project_name = param2
        elif is_version(param2):
            python_version = param2
            project_name = param1
        else:
            project_name = param1
    elif param1:
        if is_version(param1):
            python_version = param1
        else:
            project_name = param1
    # Defaults
    if not python_version:
        python_version = '3.11'
    if not project_name:
        project_name = 'app'

    dockerfile = click.prompt('Generate Dockerfile? (y/n)', default='y').lower() == 'y'
    docker_compose = click.prompt('Generate docker-compose.yml? (y/n)', default='y').lower() == 'y'
    ci_cd = click.prompt('Generate GitHub Actions pipeline? (y/n)', default='y').lower() == 'y'

    devopsPy.config(
        dockerfile=dockerfile,
        docker_compose=docker_compose,
        ci_cd=ci_cd,
        python_version=python_version,
        project_name=project_name
    )
    click.echo(f"Files generated! Python: {python_version} | Project: {project_name}\nDockerfile: {dockerfile} | docker-compose: {docker_compose} | pipeline: {ci_cd}")

@main.group()
def run():
    """Executa steps locais (lint, test)."""
    pass

@run.command()
def lint():
    devopsPy.run("lint")

@run.command()
def test():
    devopsPy.run("test")
