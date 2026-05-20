def register_routes(app):
    from backend.routes.dashboard import dashboard_bp
    from backend.routes.calendar import calendar_bp
    from backend.routes.scripts import scripts_bp
    for bp in [dashboard_bp, calendar_bp, scripts_bp]:
        app.register_blueprint(bp, url_prefix='/api')
