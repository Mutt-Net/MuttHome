from pathlib import Path
from unittest.mock import patch, MagicMock


def test_list_scripts_returns_shape(client):
    resp = client.get('/api/scripts')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'scripts' in data
    assert 'workflows' in data
    assert set(data['workflows']) == {'briefing', 'maintenance', 'parts', 'finance'}


def test_list_scripts_includes_auth(client):
    resp = client.get('/api/scripts')
    scripts = resp.get_json()['scripts']
    assert 'auth.py' in scripts


def test_run_script_not_found(client):
    resp = client.post('/api/scripts/run', json={'name': 'nonexistent.py'})
    assert resp.status_code == 404
    assert 'error' in resp.get_json()


def test_run_script_rejects_non_py(client):
    resp = client.post('/api/scripts/run', json={'name': '../backend/app.py'})
    assert resp.status_code == 404


def test_run_workflow_proxies(client):
    mock_resp = MagicMock()
    mock_resp.json.return_value = {'id': 1, 'status': 'completed', 'quest_id': 5}
    mock_resp.status_code = 201
    with patch('backend.routes.scripts.requests.post', return_value=mock_resp):
        resp = client.post('/api/workflows/run', json={'workflow': 'briefing'})
    assert resp.status_code == 201
    assert resp.get_json()['status'] == 'completed'


def test_run_workflow_muttagent_unreachable(client):
    with patch('backend.routes.scripts.requests.post', side_effect=Exception('refused')):
        resp = client.post('/api/workflows/run', json={'workflow': 'briefing'})
    assert resp.status_code == 502


def test_auth_status_no_token(client, tmp_path, monkeypatch):
    monkeypatch.setattr('backend.routes.scripts.TOKEN_FILE', tmp_path / 'missing.json')
    resp = client.get('/api/auth/status')
    assert resp.status_code == 200
    assert resp.get_json() == {'valid': False, 'expiry': None}
