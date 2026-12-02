import os
from datetime import datetime
from flask import Flask, render_template
from config import Config
from database import db, login_manager
from models import User
from auth import auth_bp
from routes import routes_bp
from automation.demo_routes import demo_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Make datetime available globally in Jinja templates
    app.jinja_env.globals['datetime'] = datetime

    @app.context_processor
    def inject_datetime():
        return dict(datetime=datetime)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(routes_bp)
    app.register_blueprint(demo_bp)

    # Error handlers (Section 17: Validation, Error Handling & Security)
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('500.html'), 500

    # Auto-seed and migrate database if needed
    with app.app_context():
        db.create_all()
        from seed import seed_database, migrate_database
        migrate_database()
        if not User.query.first():
            seed_database(app)

    return app

app = create_app()

if __name__ == '__main__':
    print("Starting TestFlow QA Management System on http://127.0.0.1:5000 ...")
    app.run(host='127.0.0.1', port=5000, debug=True)
