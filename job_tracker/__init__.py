from flask import Flask
from .config import config_map


def create_app(config_name):
    app = Flask(__name__)

    app.config["CONFIG_NAME"] = config_name
    app.config.from_object(config_map[config_name])

    from .extensions import db, migrate

    db.init_app(app)
    migrate.init_app(app, db)

    from .main import bp

    app.register_blueprint(bp)

    return app