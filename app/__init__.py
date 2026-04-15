import os
from flask import Flask
from config import config
from app.extensions import db, migrate


def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Ensure instance folder exists
    os.makedirs(os.path.join(app.root_path, '..', 'instance'), exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    from app.routes import register_blueprints
    register_blueprints(app)

    # Create tables on first run
    with app.app_context():
        db.create_all()

    return app
