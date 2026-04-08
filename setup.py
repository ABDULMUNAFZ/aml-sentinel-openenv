from setuptools import setup, find_packages

setup(
    name="aml-sentinel",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.100.0",
        "uvicorn>=0.23.0",
        "pydantic>=2.0.0",
        "openai>=1.0.0",
        "python-multipart",
        "httpx",
    ],
    entry_points={
        "console_scripts": [
            "aml-sentinel-server=server.app:main",
        ],
    },
)