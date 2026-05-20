def register_routes(app):
    from backend.routes.dashboard import dashboard_bp
    from backend.routes.calendar import calendar_bp
    for bp in [dashboard_bp, calendar_bp]:
        app.register_blueprint(bp, url_prefix='/api')
