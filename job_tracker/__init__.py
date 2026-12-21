from flask import Flask
from .config import config_map
from .errors import register_error_handlers


def create_app(config_name):
    app = Flask(__name__)

    app.config["CONFIG_NAME"] = config_name
    app.config.from_object(config_map[config_name])

    from .extensions import db, migrate
    from . import models

    db.init_app(app)
    migrate.init_app(app, db)

    from .main import bp

    app.register_blueprint(bp)

    from .auth import auth_bp
    app.register_blueprint(auth_bp)

    from .applications import applications_bp
    app.register_blueprint(applications_bp)

    register_error_handlers(app)

    return app