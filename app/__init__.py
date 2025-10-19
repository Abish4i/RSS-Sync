from flask import Flask
from config import Config
from .extensions import db, migrate, scheduler

from app import commands

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    commands.init_app(app)

    from app.main import bp as main_bp
    app.register_blueprint(main_bp)

    return app