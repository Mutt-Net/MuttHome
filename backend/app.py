from flask import Flask, jsonify
from flask_cors import CORS


def create_app():
    app = Flask(__name__)
    CORS(app)

    @app.get('/')
    def index():
        return app.response_class(
            response='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>MuttHome</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0d0d0d;color:#e0e0e0;font-family:'JetBrains Mono',monospace;display:flex;align-items:center;justify-content:center;min-height:100vh}
.panel{border:1px solid #4285F4;padding:2rem 3rem;position:relative}
.panel::before{content:'';position:absolute;inset:0;background:repeating-linear-gradient(0deg,transparent,transparent 3px,rgba(66,133,244,.03) 3px,rgba(66,133,244,.03) 4px);pointer-events:none}
h1{font-size:1.5rem;font-weight:700;color:#4285F4;letter-spacing:.1em;text-transform:uppercase}
h1::before{content:'// ';opacity:.5}
p{margin-top:.75rem;font-size:.85rem;opacity:.6}
.status{margin-top:1.25rem;font-size:.8rem;color:#30D158}
.status::before{content:'● '}
</style>
</head>
<body>
<div class="panel">
  <h1>MuttHome</h1>
  <p>Google Calendar &amp; Nest Smart Device integration</p>
  <p class="status">API ONLINE — port 5005</p>
</div>
</body>
</html>''',
            mimetype='text/html',
        )

    from backend.routes import register_routes
    register_routes(app)
    return app
