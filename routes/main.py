import os

from flask import Blueprint, abort, current_app, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_
from werkzeug.security import generate_password_hash

from methods import File_handler
from models.models import Content, File, Image, User, db

main = Blueprint("main", __name__)


def _get_content_or_404(content_id):
    item = db.session.get(Content, content_id)
    if item is None:
        abort(404)
    return item


@main.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    pagination = Content.query.order_by(Content.id.desc()).paginate(
        page=page, per_page=6, error_out=False
    )
    return render_template("Music/home.html", pagination=pagination)


@main.route("/news")
def news():
    return render_template("News/news.html", y=["a", "b", "a", "b", "a", "b"])


@main.route("/newsDetails/<int:id>")
def newsDetails(id):
    return render_template("News/details.html")


@main.route("/details/<int:id>")
def details(id):
    item = _get_content_or_404(id)
    item.views = (item.views or 0) + 1
    db.session.commit()
    return render_template("Music/details.html", item=item)


@main.route("/latest")
def latest():
    return render_template("latest.html", c=["a", "b", "b"])


@main.route("/albums")
def albums():
    return render_template("Music/albums.html", v=["a", "b", "a", "b", "a", "b"])


@main.route("/about")
def about():
    return render_template("Misc/about.html")


@main.route("/search", methods=["POST", "GET"])
def search():
    key = (request.form.get("key") or request.args.get("key") or "").strip().lower()
    keys = []
    if key:
        keys = Content.query.filter(
            or_(Content.artist_name.contains(key), Content.project_name.contains(key))
        ).all()
    alert = "ok" if keys else "none"
    return render_template("Misc/search.html", key=key, keys=keys, alert=alert)


@main.route("/searches/<string:key>")
def searches(key):
    key = key.lower()
    keys = Content.query.filter(or_(Content.artist_name == key, Content.genre == key)).all()
    return render_template("Misc/searches.html", key=key, keys=keys)


@main.route("/download/<int:id>")
def download(id):
    item = _get_content_or_404(id)
    item.downloads = (item.downloads or 0) + 1
    db.session.commit()
    return send_file(os.path.join(current_app.root_path, item.file_name), as_attachment=True)


# --------------------------- account management ---------------------------

@main.route("/manage")
@login_required
def manage():
    return render_template("account/manage/manage.html")


@main.route("/viewContent")
@login_required
def viewContent():
    content = Content.query.filter_by(user_id=current_user.id).all()
    alert = "ok" if content else "empty"
    return render_template("account/manage/viewContent.html", content=content, alert=alert)


@main.route("/edit", methods=["POST", "GET"])
@login_required
def edit():
    if request.method == "POST":
        user = current_user
        user.first_name = request.form["Name"].strip().capitalize()
        user.last_name = request.form["Surname"].strip().capitalize()
        user.username = request.form["Username"].strip().capitalize()
        new_email = request.form["Email"].strip().lower()
        if new_email != user.email and User.query.filter_by(email=new_email).first():
            return render_template("account/manage/manage.html", alert="update-failed")
        user.email = new_email
        user.phone_number = request.form.get("Phone_Number", "")
        if request.form.get("Password"):
            user.password = generate_password_hash(request.form["Password"])
        db.session.commit()
        return render_template("account/manage/manage.html", alert="update-success")

    return render_template("account/manage/edit.html", User_data=current_user)


@main.route("/upload", methods=["POST", "GET"])
@login_required
def upload():
    if request.method == "GET":
        return render_template("account/manage/upload.html")

    cfg = current_app.config
    if "Image" not in request.files or "File" not in request.files:
        return render_template("account/manage/manage.html", status="failed")

    project_type = request.form["Project_Type"].strip().lower()
    target_folder = cfg["SINGLES_FOLDER"] if project_type == "single" else cfg["ALBUMS_FOLDER"]

    art = File_handler(request.files["Image"], cfg["ART_FOLDER"], cfg["ALLOWED_EXTENSIONS"])
    music = File_handler(request.files["File"], target_folder, cfg["ALLOWED_EXTENSIONS"])
    if not (art[0] and music[0]):
        return render_template("account/manage/manage.html", status="failed")

    request.files["Image"].save(os.path.join(current_app.root_path, art[1]))
    request.files["File"].save(os.path.join(current_app.root_path, music[1]))

    content = Content(
        project_name=request.form["Project_Name"].strip().lower(),
        project_type=project_type,
        artist_name=request.form["Artist_Name"].strip().lower(),
        year=request.form.get("Year", type=int),
        user_id=current_user.id,
        description=request.form.get("Description", ""),
        genre=request.form["Genre"].strip().lower(),
        image_name=art[1],
        file_name=music[1],
    )
    db.session.add(content)
    db.session.flush()  # assigns content.id
    db.session.add(Image(image_name=art[1], project_id=content.id))
    db.session.add(File(file_name=music[1], project_id=content.id))
    db.session.commit()

    return render_template("account/manage/manage.html", status="success")


@main.app_errorhandler(404)
def page_not_found(error):
    return render_template("Misc/not_found.html"), 404
