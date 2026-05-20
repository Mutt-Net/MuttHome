from flask import Blueprint, jsonify, request
from backend.calendar_client import get_upcoming_events

calendar_bp = Blueprint('calendar', __name__)


@calendar_bp.get('/calendar/events')
def calendar_events():
    days = request.args.get('days', 60, type=int)
    return jsonify(get_upcoming_events(days=days))
