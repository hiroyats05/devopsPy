from setuptools import setup, find_packages

setup(
    name='devopsPy',
    version='0.1.0',
    description='Automatiza pipelines CI/CD, Dockerfile e docker-compose para projetos Python',
    author='Samuel Hiroshi P. Yatabe',
    packages=find_packages(),
    install_requires=[
        'click',
        'ruff',
        'pytest',
    ],
    entry_points={
        'console_scripts': [
            'devopspy=devopsPy.cli:main',
        ],
    },
    include_package_data=True,
    python_requires='>=3.7',
)
