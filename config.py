import json
import os
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent
CONFIG_PATH = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "api_base_url": "https://api.deepseek.com/v1",
    "api_key": "",
    "api_key_env": "",
    "model": "deepseek-chat",
    "temperature": 0.7,
    "max_tokens": 500
}


def load_config():
    if not CONFIG_PATH.exists():
        return DEFAULT_CONFIG.copy()

    try:
        with CONFIG_PATH.open("r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict):
            return {**DEFAULT_CONFIG, **data}

    except (OSError, ValueError):
        pass

    return DEFAULT_CONFIG.copy()


def save_config(config):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    with CONFIG_PATH.open("w", encoding="utf-8") as f:
        json.dump(
            config,
            f,
            indent=4,
            ensure_ascii=False
        )