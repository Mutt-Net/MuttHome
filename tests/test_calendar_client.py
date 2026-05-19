from unittest.mock import MagicMock, patch

from backend.calendar_client import get_upcoming_events


def _make_event(summary, date_str, timed=False):
    start = {'dateTime': f'{date_str}T09:00:00Z'} if timed else {'date': date_str}
    return {'summary': summary, 'start': start}


def test_returns_empty_when_no_credentials():
    with patch('backend.calendar_client.get_credentials', return_value=None):
        assert get_upcoming_events() == []


def test_returns_empty_on_api_error():
    mock_creds = MagicMock()
    mock_creds.valid = True
    with patch('backend.calendar_client.get_credentials', return_value=mock_creds), \
         patch('backend.calendar_client.build', side_effect=Exception('API down')):
        assert get_upcoming_events() == []


def test_maps_all_day_events():
    mock_creds = MagicMock()
    events = [_make_event('Birthday', '2026-05-25')]
    mock_service = MagicMock()
    mock_service.events().list().execute.return_value = {'items': events}
    with patch('backend.calendar_client.get_credentials', return_value=mock_creds), \
         patch('backend.calendar_client.build', return_value=mock_service):
        result = get_upcoming_events()
    assert result == [{'title': 'Birthday', 'date': '2026-05-25'}]


def test_maps_timed_events():
    mock_creds = MagicMock()
    events = [_make_event('Meeting', '2026-05-26', timed=True)]
    mock_service = MagicMock()
    mock_service.events().list().execute.return_value = {'items': events}
    with patch('backend.calendar_client.get_credentials', return_value=mock_creds), \
         patch('backend.calendar_client.build', return_value=mock_service):
        result = get_upcoming_events()
    assert result == [{'title': 'Meeting', 'date': '2026-05-26'}]


def test_skips_events_with_no_date():
    mock_creds = MagicMock()
    events = [{'summary': 'Ghost', 'start': {}}]
    mock_service = MagicMock()
    mock_service.events().list().execute.return_value = {'items': events}
    with patch('backend.calendar_client.get_credentials', return_value=mock_creds), \
         patch('backend.calendar_client.build', return_value=mock_service):
        result = get_upcoming_events()
    assert result == []
