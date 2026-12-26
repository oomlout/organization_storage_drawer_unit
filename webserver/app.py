"""Serve the two V210 design workflows on this machine."""
from pathlib import Path
import sys
from flask import Flask

ROOT = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))

from webserver.routes import register_blueprints


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.update(REPO_ROOT=ROOT, HOST="127.0.0.1", PORT=5703)
    app.config.update(config_overrides or {})
    register_blueprints(app)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=False, host=app.config["HOST"], port=app.config["PORT"])
