from flask import Blueprint, jsonify

from backend.calendar_client import get_upcoming_events
from backend.sdm_client import get_device_summary

dashboard_bp = Blueprint('dashboard', __name__)



@dashboard_bp.get('/dashboard-summary')
def dashboard_summary():
    upcoming = get_upcoming_events()
    recent, alerts = get_device_summary()
    return jsonify({'alerts': alerts, 'recent': recent, 'upcoming': upcoming})
