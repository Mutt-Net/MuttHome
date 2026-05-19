import os
from unittest.mock import MagicMock, patch

from backend.sdm_client import get_device_summary

_THERMOSTAT_DEVICE = {
    'name': 'enterprises/proj/devices/abc123',
    'type': 'sdm.devices.types.THERMOSTAT',
    'traits': {
        'sdm.devices.traits.Temperature': {'ambientTemperatureCelsius': 21.0},
        'sdm.devices.traits.ThermostatHvac': {'status': 'HEATING'},
        'sdm.devices.traits.Info': {'customName': 'Living Room'},
    },
    'parentRelations': [],
}

_COLD_THERMOSTAT = {
    **_THERMOSTAT_DEVICE,
    'traits': {
        **_THERMOSTAT_DEVICE['traits'],
        'sdm.devices.traits.Temperature': {'ambientTemperatureCelsius': 3.0},
        'sdm.devices.traits.ThermostatHvac': {'status': 'OFF'},
    },
}

_OFFLINE_CAMERA = {
    'name': 'enterprises/proj/devices/cam1',
    'type': 'sdm.devices.types.CAMERA',
    'traits': {
        'sdm.devices.traits.Connectivity': {'status': 'OFFLINE'},
        'sdm.devices.traits.Info': {'customName': 'Front Door'},
    },
    'parentRelations': [],
}


def test_returns_empty_when_no_project_id():
    with patch.dict(os.environ, {'GOOGLE_PROJECT_ID': ''}):
        recent, alerts = get_device_summary()
    assert recent == [] and alerts == []


def test_returns_empty_when_no_credentials():
    with patch.dict(os.environ, {'GOOGLE_PROJECT_ID': 'myproj'}), \
         patch('backend.sdm_client.get_credentials', return_value=None):
        recent, alerts = get_device_summary()
    assert recent == [] and alerts == []


def test_thermostat_produces_recent_item():
    mock_service = MagicMock()
    mock_service.enterprises().devices().list().execute.return_value = {'devices': [_THERMOSTAT_DEVICE]}
    with patch.dict(os.environ, {'GOOGLE_PROJECT_ID': 'myproj'}), \
         patch('backend.sdm_client.get_credentials', return_value=MagicMock()), \
         patch('backend.sdm_client.build', return_value=mock_service):
        recent, alerts = get_device_summary()
    assert len(recent) == 1
    assert recent[0]['tool'] == 'Thermostat'
    assert 'Living Room' in recent[0]['text']
    assert '21.0°C' in recent[0]['text']
    assert alerts == []


def test_low_temp_produces_critical_alert():
    mock_service = MagicMock()
    mock_service.enterprises().devices().list().execute.return_value = {'devices': [_COLD_THERMOSTAT]}
    with patch.dict(os.environ, {'GOOGLE_PROJECT_ID': 'myproj'}), \
         patch('backend.sdm_client.get_credentials', return_value=MagicMock()), \
         patch('backend.sdm_client.build', return_value=mock_service):
        recent, alerts = get_device_summary()
    assert len(alerts) == 1
    assert alerts[0]['severity'] == 'critical'
    assert '3.0°C' in alerts[0]['detail']


def test_offline_camera_produces_urgent_alert():
    mock_service = MagicMock()
    mock_service.enterprises().devices().list().execute.return_value = {'devices': [_OFFLINE_CAMERA]}
    with patch.dict(os.environ, {'GOOGLE_PROJECT_ID': 'myproj'}), \
         patch('backend.sdm_client.get_credentials', return_value=MagicMock()), \
         patch('backend.sdm_client.build', return_value=mock_service):
        recent, alerts = get_device_summary()
    assert len(alerts) == 1
    assert alerts[0]['severity'] == 'urgent'
    assert 'Front Door' in alerts[0]['title']


def test_returns_empty_on_api_error():
    with patch.dict(os.environ, {'GOOGLE_PROJECT_ID': 'myproj'}), \
         patch('backend.sdm_client.get_credentials', return_value=MagicMock()), \
         patch('backend.sdm_client.build', side_effect=Exception('SDM offline')):
        recent, alerts = get_device_summary()
    assert recent == [] and alerts == []
