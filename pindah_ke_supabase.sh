
cd "$(dirname "$0")/engine" || exit 1
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt
python ../scripts/pindah_ke_supabase.py --buat-skema "$@"
