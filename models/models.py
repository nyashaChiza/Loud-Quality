from flask_login import LoginManager, UserMixin
from flask_sqlalchemy import SQLAlchemy

# Extensions are created unbound and attached to the app in app.create_app()
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = "auth.login"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    status = db.Column(db.String(50))
    user_type = db.Column(db.String(50))
    username = db.Column(db.String(50))
    password = db.Column(db.String(255))  # werkzeug hashes are > 50 chars
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone_number = db.Column(db.String(50))


class Content(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_name = db.Column(db.String(50))
    project_type = db.Column(db.String(50))
    artist_name = db.Column(db.String(50))
    year = db.Column(db.Integer())
    user_id = db.Column(db.Integer(), db.ForeignKey("user.id"))
    description = db.Column(db.String(375))
    genre = db.Column(db.String(50))
    image_name = db.Column(db.String(255))
    file_name = db.Column(db.String(255))
    views = db.Column(db.Integer(), default=0)
    downloads = db.Column(db.Integer(), default=0)


class Image(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    image_name = db.Column(db.String(255))
    project_id = db.Column(db.Integer(), db.ForeignKey("content.id"))


class File(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    file_name = db.Column(db.String(255))
    project_id = db.Column(db.Integer(), db.ForeignKey("content.id"))
    downloads = db.Column(db.Integer(), default=0)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def insert_to_db(obj):
    db.session.add(obj)
    db.session.commit()
