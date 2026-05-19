import os
from datetime import datetime, timezone

from googleapiclient.discovery import build

from backend.auth import get_credentials

_THERMOSTAT = 'sdm.devices.types.THERMOSTAT'
_CAMERA = 'sdm.devices.types.CAMERA'
_DOORBELL = 'sdm.devices.types.DOORBELL'

_TRAIT_TEMP = 'sdm.devices.traits.Temperature'
_TRAIT_HVAC = 'sdm.devices.traits.ThermostatHvac'
_TRAIT_INFO = 'sdm.devices.traits.Info'
_TRAIT_CONN = 'sdm.devices.traits.Connectivity'

_TEMP_LOW = 5.0
_TEMP_HIGH = 30.0


def _device_name(device: dict) -> str:
    traits = device.get('traits', {})
    custom = traits.get(_TRAIT_INFO, {}).get('customName', '')
    if custom:
        return custom
    relations = device.get('parentRelations', [])
    if relations:
        return relations[0].get('displayName', '')
    return device.get('name', '').rsplit('/', 1)[-1]


def get_device_summary() -> tuple[list[dict], list[dict]]:
    project_id = os.environ.get('GOOGLE_PROJECT_ID', '').strip()
    if not project_id:
        return [], []

    try:
        creds = get_credentials()
        if creds is None:
            return [], []

        service = build('smartdevicemanagement', 'v1', credentials=creds)
        parent = f'enterprises/{project_id}'
        result = service.enterprises().devices().list(parent=parent).execute()

        recent: list[dict] = []
        alerts: list[dict] = []
        now = datetime.now(timezone.utc).isoformat()

        for device in result.get('devices', []):
            device_type = device.get('type', '')
            traits = device.get('traits', {})
            name = _device_name(device)

            if device_type == _THERMOSTAT:
                temp = traits.get(_TRAIT_TEMP, {}).get('ambientTemperatureCelsius')
                hvac_status = traits.get(_TRAIT_HVAC, {}).get('status', '')

                if temp is not None:
                    temp_str = f'{temp:.1f}°C'
                    hvac_label = hvac_status.capitalize() if hvac_status else 'Idle'
                    recent.append({
                        'tool': 'Thermostat',
                        'text': f'{name}: {temp_str} — {hvac_label}',
                        'timestamp': now,
                    })

                    if temp < _TEMP_LOW:
                        alerts.append({
                            'title': name,
                            'detail': f'Temperature: {temp_str} (critically low)',
                            'severity': 'critical',
                        })
                    elif temp > _TEMP_HIGH:
                        alerts.append({
                            'title': name,
                            'detail': f'Temperature: {temp_str} (high)',
                            'severity': 'urgent',
                        })

                if hvac_status == 'ERROR':
                    alerts.append({
                        'title': name,
                        'detail': 'HVAC system error',
                        'severity': 'critical',
                    })

            elif device_type in (_CAMERA, _DOORBELL):
                connectivity = traits.get(_TRAIT_CONN, {}).get('status', 'ONLINE')
                if connectivity == 'OFFLINE':
                    label = 'Camera' if device_type == _CAMERA else 'Doorbell'
                    alerts.append({
                        'title': name,
                        'detail': f'{label} offline',
                        'severity': 'urgent',
                    })

        return recent, alerts

    except Exception:
        return [], []
