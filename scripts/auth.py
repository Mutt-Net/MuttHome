"""Run once to authorise MuttHome with Google.

Opens a browser window → sign in → grants Calendar + SDM scopes.
Writes token.json to the project root. Do not commit token.json.

Usage:
    cd Z:\\Python\\MuttHome
    python scripts/auth.py
"""
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).parent.parent
CREDENTIALS_FILE = ROOT / 'credentials.json'
TOKEN_FILE = ROOT / 'token.json'

SCOPES = [
    'https://www.googleapis.com/auth/calendar.readonly',
    'https://www.googleapis.com/auth/sdm.service',
]


def main() -> None:
    if not CREDENTIALS_FILE.exists():
        raise FileNotFoundError(
            f'credentials.json not found at {CREDENTIALS_FILE}\n'
            'Download it from Google Cloud Console and place it in the project root.'
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
    creds = flow.run_local_server(port=0)
    TOKEN_FILE.write_text(creds.to_json())
    print(f'Token saved to {TOKEN_FILE}')


if __name__ == '__main__':
    main()
