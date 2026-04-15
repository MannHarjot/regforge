def register_blueprints(app):
    from app.routes.main import main_bp
    from app.routes.projects import projects_bp
    from app.routes.upload import upload_bp
    from app.routes.registers import registers_bp
    from app.routes.validation import validation_bp
    from app.routes.diff import diff_bp
    from app.routes.generate import generate_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(registers_bp)
    app.register_blueprint(validation_bp)
    app.register_blueprint(diff_bp)
    app.register_blueprint(generate_bp)
