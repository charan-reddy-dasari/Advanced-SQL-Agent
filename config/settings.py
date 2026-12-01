import os
from dotenv import load_dotenv

load_dotenv(override=True)

DB_CONFIG = {
    "database": os.getenv("DB_NAME"),
    "username": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "host": os.getenv("DB_HOST"),
    "port": os.getenv("DB_PORT")
}

LLM_CONFIG = {
    "model": os.getenv("LLM_MODEL_NAME", "qwen/qwen3.8-27b"),
    "temperature": float(os.getenv("LLM_TEMPERATURE", 0.7)),
    "api_key": os.getenv("LLM_API_KEY")
}