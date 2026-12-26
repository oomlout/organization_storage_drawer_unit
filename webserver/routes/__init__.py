"""Public workshop routes."""
from flask import redirect


def register_blueprints(app):
    from webserver.routes.planner import planner
    app.register_blueprint(planner)

    @app.get("/")
    @app.get("/drawers")
    @app.get("/compare")
    @app.get("/explore")
    def home():
        return redirect("/planner/")
