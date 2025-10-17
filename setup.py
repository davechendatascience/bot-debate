"""Setup script for bot-debate."""

from setuptools import setup, find_packages

setup(
    name="bot-debate",
    version="0.1.0",
    description="A CLI system for LLM debates using Perplexity's sonar-reasoning",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8",
    install_requires=[
        "aiohttp>=3.8.0",
        "pydantic>=2.0.0",
        "pyyaml>=6.0",
        "click>=8.0.0",
        "rich>=13.0.0",
        "python-dotenv>=1.0.0",
        "openai>=1.0.0",
        "anthropic>=0.3.0",
        "tiktoken>=0.5.0",
        "numpy>=1.24.0",
    ],
    entry_points={
        "console_scripts": [
            "bot-debate=bot_debate.cli.interface:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
