from datetime import datetime, timedelta, timezone

from googleapiclient.discovery import build

from backend.auth import get_credentials

_DAYS_AHEAD = 14


def get_upcoming_events(days: int = _DAYS_AHEAD) -> list[dict]:
    try:
        creds = get_credentials()
        if creds is None:
            return []

        service = build('calendar', 'v3', credentials=creds)

        now = datetime.now(timezone.utc)
        time_min = now.isoformat()
        time_max = (now + timedelta(days=days)).isoformat()

        result = (
            service.events()
            .list(
                calendarId='primary',
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy='startTime',
                maxResults=50,
            )
            .execute()
        )

        items = []
        for event in result.get('items', []):
            title = event.get('summary', '(No title)')
            start_raw = event['start'].get('dateTime', event['start'].get('date', ''))
            end_raw = event.get('end', {}).get('dateTime', event.get('end', {}).get('date', ''))
            all_day = 'dateTime' not in event['start']
            date_str = start_raw[:10]
            start_time = start_raw[11:16] if not all_day and len(start_raw) > 10 else None
            end_time = end_raw[11:16] if not all_day and len(end_raw) > 10 else None
            if date_str:
                items.append({
                    'title': title,
                    'date': date_str,
                    'start_time': start_time,
                    'end_time': end_time,
                    'all_day': all_day,
                })

        return items

    except Exception:
        return []
