import subprocess
from pathlib import Path

import requests
from flask import Blueprint, jsonify, request

scripts_bp = Blueprint('scripts', __name__)

_ROOT = Path(__file__).parent.parent.parent
TOKEN_FILE = _ROOT / 'token.json'
_SCRIPTS_DIR = _ROOT / 'scripts'
_MUTTAGENT = 'http://localhost:5006'
_WORKFLOWS = ['briefing', 'maintenance', 'parts', 'finance']


@scripts_bp.get('/scripts')
def list_scripts():
    scripts = sorted(
        f.name for f in _SCRIPTS_DIR.glob('*.py')
        if f.name != '__init__.py'
    )
    return jsonify({'scripts': scripts, 'workflows': _WORKFLOWS})


@scripts_bp.post('/scripts/run')
def run_script():
    name = (request.get_json() or {}).get('name', '')
    if '/' in name or '\\' in name or not name.endswith('.py'):
        return jsonify({'error': 'Invalid script name'}), 404
    script_path = _SCRIPTS_DIR / name
    if not script_path.exists():
        return jsonify({'error': f'Script not found: {name}'}), 404
    try:
        result = subprocess.run(
            ['python', str(script_path)],
            capture_output=True, text=True, timeout=30,
            cwd=str(_ROOT),
        )
        return jsonify({
            'stdout': result.stdout,
            'stderr': result.stderr,
            'exit_code': result.returncode,
        })
    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Script timed out (30s)'}), 504


@scripts_bp.post('/workflows/run')
def run_workflow():
    workflow = (request.get_json() or {}).get('workflow', '')
    try:
        resp = requests.post(
            f'{_MUTTAGENT}/api/jobs/run',
            json={'workflow': workflow},
            timeout=120,
        )
        return jsonify(resp.json()), resp.status_code
    except Exception as e:
        return jsonify({'error': str(e)}), 502


@scripts_bp.get('/auth/status')
def auth_status():
    if not TOKEN_FILE.exists():
        return jsonify({'valid': False, 'expiry': None})
    try:
        from backend.auth import get_credentials
        creds = get_credentials()
        valid = creds is not None and creds.valid
        expiry = creds.expiry.isoformat() if creds and creds.expiry else None
        return jsonify({'valid': valid, 'expiry': expiry})
    except Exception:
        return jsonify({'valid': False, 'expiry': None})


@scripts_bp.post('/auth/reauth')
def reauth():
    script_path = _SCRIPTS_DIR / 'auth.py'
    subprocess.Popen(['python', str(script_path)], cwd=str(_ROOT))
    return jsonify({'status': 'auth flow started — check your browser'})
