# ---------------------------------------------------------------------------
# app/auth/routes.py
# Staff login and logout.
#
# Only teachers/admins log in. Students browse the hub without an account,
# so there is no registration page here.
# ---------------------------------------------------------------------------

from urllib.parse import urlparse

from flask import current_app, flash, redirect, render_template, request, session, url_for
from flask_login import login_user, logout_user
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from . import bp
from ..extensions import db
from ..models import Student, User


def _safe_next(target):
    """Validate the ?next= redirect target.

    Only allow same-site (relative) paths. This blocks "open redirect" abuse
    where an attacker crafts a login link that bounces to their own site.
    """
    if not target:
        return None
    parsed = urlparse(target)
    if parsed.netloc:   # an absolute URL pointing at another host
        return None
    return target


@bp.route("/auth/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()

        # One generic error message for both wrong user and wrong password,
        # so attackers cannot tell which usernames exist.
        if user is None or not user.active or not user.check_password(password):
            flash("Invalid username or password.", "error")
            return render_template("auth/login.html"), 401

        login_user(user)
        target = _safe_next(request.args.get("next"))
        return redirect(target or url_for("hub.index"))

    return render_template("auth/login.html")


def _password_reset_serializer():
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="student-password-reset")


def _valid_password(password):
    return len(password) >= 8


@bp.route("/auth/student/signup", methods=["GET", "POST"])
def student_signup():
    if request.method == "POST":
        kosen_id = request.form.get("kosen_id", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        student = Student.query.filter_by(kosen_id=kosen_id, active=True).first()
        if student is None:
            flash("KOSEN ID not found in the class roster.", "error")
            return render_template("auth/student_signup.html"), 400
        if not student.email or student.email.lower() != email:
            flash("The email does not match the class roster.", "error")
            return render_template("auth/student_signup.html"), 400
        if student.password_hash:
            flash("This account already has a password. Use Forgot password if needed.", "error")
            return render_template("auth/student_signup.html"), 400
        if not _valid_password(password):
            flash("Password must be at least 8 characters.", "error")
            return render_template("auth/student_signup.html"), 400
        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("auth/student_signup.html"), 400

        student.set_password(password)
        db.session.commit()
        flash("Student account created. Please log in.", "success")
        return redirect(url_for("hub.index"))

    return render_template("auth/student_signup.html")


@bp.route("/auth/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        kosen_id = request.form.get("kosen_id", "").strip()
        password = request.form.get("password", "")
        student = Student.query.filter_by(kosen_id=kosen_id, active=True).first()

        if student is None or not student.check_password(password):
            flash("Invalid KOSEN ID or password.", "error")
            return render_template("auth/student_login.html"), 401

        session["student_id"] = student.id
        flash("Logged in.", "success")
        return redirect(url_for("hub.index"))

    return render_template("auth/student_login.html")


@bp.route("/auth/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        kosen_id = request.form.get("kosen_id", "").strip()
        student = Student.query.filter_by(kosen_id=kosen_id, active=True).first()
        if student is not None and student.password_hash:
            token = _password_reset_serializer().dumps(student.id)
            reset_url = url_for("auth.reset_password", token=token, _external=True)
            current_app.logger.info("Student password reset link: %s", reset_url)

        flash("If that account exists, password reset instructions have been requested.", "success")
        return redirect(url_for("auth.student_login"))

    return render_template("auth/forgot_password.html")


@bp.route("/auth/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    try:
        student_id = _password_reset_serializer().loads(token, max_age=3600)
    except (BadSignature, SignatureExpired):
        flash("This password reset link is invalid or expired.", "error")
        return redirect(url_for("auth.forgot_password"))

    student = db.session.get(Student, student_id)
    if student is None:
        flash("This account no longer exists.", "error")
        return redirect(url_for("auth.forgot_password"))

    if request.method == "POST":
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not _valid_password(password):
            flash("Password must be at least 8 characters.", "error")
            return render_template("auth/reset_password.html", token=token), 400
        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("auth/reset_password.html", token=token), 400
        student.set_password(password)
        db.session.commit()
        flash("Password updated. You can now log in.", "success")
        return redirect(url_for("auth.student_login"))

    return render_template("auth/reset_password.html", token=token)


@bp.route("/auth/logout", methods=["POST"])
def logout():
    # POST only (with CSRF token) so a random image/link cannot log people out.
    logout_user()
    session.pop("student_id", None)
    flash("Logged out.", "success")
    return redirect(url_for("hub.index"))
