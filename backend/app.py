from flask import Flask
from flask_cors import CORS


def create_app():
    app = Flask(__name__, static_folder='../frontend/dist', static_url_path='')
    CORS(app)

    from backend.routes import register_routes
    register_routes(app)

    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        return app.send_static_file('index.html')

    return app
