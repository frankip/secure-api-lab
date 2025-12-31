param(
    [switch]$Seed
)

# Create virtual environment, install deps, optionally seed DB, and run app
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if ($Seed) {
    python scripts/seeds.py
}

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
