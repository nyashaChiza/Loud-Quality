from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from models.models import User, insert_to_db

auth = Blueprint("auth", __name__, url_prefix="/auth")


@auth.route("/login", methods=["POST", "GET"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.manage"))

    if request.method == "POST":
        email = request.form["Email"].strip().lower()
        user = User.query.filter_by(email=email).first()
        if user is None or not check_password_hash(user.password, request.form["Password"]):
            return render_template("account/account.html", alert="login-failed")

        login_user(user)
        return redirect(url_for("main.manage"))

    return render_template("account/account.html")


@auth.route("/sign-up", methods=["POST", "GET"])
def sign_up():
    if request.method == "POST":
        email = request.form["Email"].strip().lower()
        if User.query.filter_by(email=email).first():
            return render_template("account/signup.html", alert="email-taken")

        user = User(
            first_name=request.form["Name"].strip().capitalize(),
            last_name=request.form["Surname"].strip().capitalize(),
            username=request.form["Username"].strip().capitalize(),
            email=email,
            password=generate_password_hash(request.form["Password"]),
            phone_number=request.form.get("Phone_Number", ""),
            user_type="Client",
            status="active",
        )
        insert_to_db(user)
        return render_template("account/account.html", alert="signup-success")

    return render_template("account/signup.html")


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
