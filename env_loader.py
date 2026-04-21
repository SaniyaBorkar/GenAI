from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv


def load_environment() -> None:
    project_root = Path(__file__).resolve().parent
    load_dotenv(project_root / '.env', override=False)
    load_dotenv(project_root / '.env.example', override=False)
#  This function loads environment variables from .env files. It first determines the project root directory and then loads variables from both .env and .env.example files, without overriding existing variables.