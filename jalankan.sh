
cd "$(dirname "$0")/engine" || exit 1
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
echo "Buka http://localhost:8000"
python -m uvicorn main:app --port 8000
