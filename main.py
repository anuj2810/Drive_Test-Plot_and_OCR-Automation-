# File: main.py
# Project: Full Automation Script

import os


def _load_env_from_file(env_path: str = ".env"):
    """Load key=value pairs from a .env file into process environment."""
    try:
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" in line:
                        key, value = line.split("=", 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        if key and (key not in os.environ):
                            os.environ[key] = value
    except Exception:
        # Silently continue if .env cannot be read; modules should handle missing vars.
        pass


# Load env before importing modules that rely on it
_load_env_from_file()

from src.work_flow import run_full_automation


# ✅ Entry point
if __name__ == "__main__":
    run_full_automation()
