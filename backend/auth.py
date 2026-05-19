import threading
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

ROOT = Path(__file__).parent.parent
TOKEN_FILE = ROOT / 'token.json'
CREDENTIALS_FILE = ROOT / 'credentials.json'

SCOPES = [
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/sdm.service',
]

_lock = threading.Lock()


def get_credentials() -> Credentials | None:
    with _lock:
        if not TOKEN_FILE.exists():
            return None
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            TOKEN_FILE.write_text(creds.to_json())
        return creds if creds.valid else None
