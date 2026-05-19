from unittest.mock import patch


def test_endpoint_returns_empty_when_no_token(client):
    with patch('backend.calendar_client.get_credentials', return_value=None), \
         patch('backend.sdm_client.get_credentials', return_value=None):
        r = client.get('/api/dashboard-summary')
    assert r.status_code == 200
    data = r.get_json()
    assert data == {'alerts': [], 'recent': [], 'upcoming': []}


def test_endpoint_merges_calendar_events(client):
    cal_items = [
        {'title': 'Dentist', 'date': '2026-05-25'},
        {'title': 'MOT', 'date': '2026-05-28'},
    ]
    with patch('backend.routes.dashboard.get_upcoming_events', return_value=cal_items), \
         patch('backend.routes.dashboard.get_device_summary', return_value=([], [])):
        r = client.get('/api/dashboard-summary')
    assert r.status_code == 200
    data = r.get_json()
    assert len(data['upcoming']) == 2
    assert data['upcoming'][0]['title'] == 'Dentist'
    assert data['upcoming'][0]['date'] == '2026-05-25'
    assert data['alerts'] == []
    assert data['recent'] == []


def test_endpoint_merges_sdm_data(client):
    sdm_recent = [{'tool': 'Thermostat', 'text': 'Living Room: 21.0°C — Heating', 'timestamp': '2026-05-19T10:00:00+00:00'}]
    sdm_alerts = [{'title': 'Garage', 'detail': 'Temperature: 3.0°C (critically low)', 'severity': 'critical'}]
    with patch('backend.routes.dashboard.get_upcoming_events', return_value=[]), \
         patch('backend.routes.dashboard.get_device_summary', return_value=(sdm_recent, sdm_alerts)):
        r = client.get('/api/dashboard-summary')
    assert r.status_code == 200
    data = r.get_json()
    assert len(data['recent']) == 1
    assert data['recent'][0]['tool'] == 'Thermostat'
    assert len(data['alerts']) == 1
    assert data['alerts'][0]['severity'] == 'critical'


def test_endpoint_survives_client_exceptions(client):
    with patch('backend.routes.dashboard.get_upcoming_events', side_effect=Exception('network down')), \
         patch('backend.routes.dashboard.get_device_summary', side_effect=Exception('api error')):
        r = client.get('/api/dashboard-summary')
    assert r.status_code == 500
