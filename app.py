import os

from flask import Flask
from flask_migrate import Migrate

from models.models import db, login_manager
from routes.auth import auth
from routes.main import main
from routes.news import news
from config.settings import get_settings

migrate = Migrate()


def create_app():
    settings = get_settings()
    app = Flask(__name__)
    app.config.update(
        ALLOWED_EXTENSIONS=[e.strip().lower() for e in settings.ALLOWED_EXTENSIONS],
        ART_FOLDER=settings.ART_FOLDER,
        FILE_FOLDER=settings.FILE_FOLDER,
        SINGLES_FOLDER=settings.SINGLES_FOLDER,
        ALBUMS_FOLDER=settings.ALBUMS_FOLDER,
        SECRET_KEY=settings.SECRET_KEY,
        SQLALCHEMY_TRACK_MODIFICATIONS=settings.SQLALCHEMY_TRACK_MODIFICATIONS,
        SQLALCHEMY_DATABASE_URI=settings.SQLALCHEMY_DATABASE_URI,
    )

    # Make sure upload folders exist
    for key in ("ART_FOLDER", "FILE_FOLDER", "SINGLES_FOLDER", "ALBUMS_FOLDER"):
        os.makedirs(os.path.join(app.root_path, app.config[key]), exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    app.register_blueprint(auth)
    app.register_blueprint(main)
    app.register_blueprint(news)

    @app.teardown_request
    def shutdown_session(exception=None):
        db.session.remove()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
