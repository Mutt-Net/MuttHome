from unittest.mock import patch


def test_calendar_events_returns_list(client):
    events = [
        {'title': 'Meeting', 'date': '2026-05-21', 'start_time': '10:00', 'end_time': '11:00', 'all_day': False}
    ]
    with patch('backend.routes.calendar.get_upcoming_events', return_value=events):
        resp = client.get('/api/calendar/events')
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]['title'] == 'Meeting'
    assert data[0]['start_time'] == '10:00'


def test_calendar_events_passes_days_param(client):
    with patch('backend.routes.calendar.get_upcoming_events', return_value=[]) as mock:
        client.get('/api/calendar/events?days=14')
    mock.assert_called_once_with(days=14)


def test_calendar_events_default_60_days(client):
    with patch('backend.routes.calendar.get_upcoming_events', return_value=[]) as mock:
        client.get('/api/calendar/events')
    mock.assert_called_once_with(days=60)
