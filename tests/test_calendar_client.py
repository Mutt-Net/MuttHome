import pytest
from unittest.mock import MagicMock, patch

from backend.calendar_client import get_upcoming_events


@pytest.fixture
def mock_creds():
    return MagicMock()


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
    assert result == [{'title': 'Birthday', 'date': '2026-05-25', 'start_time': None, 'end_time': None, 'all_day': True}]


def test_maps_timed_events():
    mock_creds = MagicMock()
    events = [_make_event('Meeting', '2026-05-26', timed=True)]
    mock_service = MagicMock()
    mock_service.events().list().execute.return_value = {'items': events}
    with patch('backend.calendar_client.get_credentials', return_value=mock_creds), \
         patch('backend.calendar_client.build', return_value=mock_service):
        result = get_upcoming_events()
    assert result == [{'title': 'Meeting', 'date': '2026-05-26', 'start_time': '09:00', 'end_time': None, 'all_day': False}]


def test_skips_events_with_no_date():
    mock_creds = MagicMock()
    events = [{'summary': 'Ghost', 'start': {}}]
    mock_service = MagicMock()
    mock_service.events().list().execute.return_value = {'items': events}
    with patch('backend.calendar_client.get_credentials', return_value=mock_creds), \
         patch('backend.calendar_client.build', return_value=mock_service):
        result = get_upcoming_events()
    assert result == []


def test_get_upcoming_events_timed_event(mock_creds):
    event = {
        'summary': 'Dentist',
        'start': {'dateTime': '2026-05-21T10:00:00+01:00'},
        'end':   {'dateTime': '2026-05-21T11:00:00+01:00'},
    }
    with patch('backend.calendar_client.build') as mock_build:
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_service.events().list().execute.return_value = {'items': [event]}
        with patch('backend.calendar_client.get_credentials', return_value=mock_creds):
            result = get_upcoming_events(days=7)
    assert result[0]['start_time'] == '10:00'
    assert result[0]['end_time'] == '11:00'
    assert result[0]['all_day'] is False


def test_get_upcoming_events_all_day_event(mock_creds):
    event = {
        'summary': 'Bank Holiday',
        'start': {'date': '2026-05-25'},
        'end':   {'date': '2026-05-26'},
    }
    with patch('backend.calendar_client.build') as mock_build:
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_service.events().list().execute.return_value = {'items': [event]}
        with patch('backend.calendar_client.get_credentials', return_value=mock_creds):
            result = get_upcoming_events(days=7)
    assert result[0]['all_day'] is True
    assert result[0]['start_time'] is None
    assert result[0]['end_time'] is None
    assert result[0]['date'] == '2026-05-25'
