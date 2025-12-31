#!/usr/bin/env bash
set -e

# Create & activate venv, install deps, seed DB, and run the app
python3 -m venv .venv
source .venv/bin/activate
# pip install --upgrade pip
pip install -r requirements.txt

# Seed the database (creates app.db)
python3 scripts/seeds.py

# Run the FastAPI app
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
