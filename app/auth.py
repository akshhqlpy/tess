
import os

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)

from authlib.integrations.flask_client import OAuth

auth_bp = Blueprint("auth", __name__)

oauth = OAuth()


def init_auth(app):
    oauth.init_app(app)

    oauth.register(
        name="google",
        client_id=os.getenv("GOOGLE_CLIENT_ID"),
        client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
        server_metadata_url=(
            "https://accounts.google.com/.well-known/openid-configuration"
        ),
        client_kwargs={
            "scope": "openid email profile"
        }
    )

    oauth.register(
        name="apple",
        client_id=os.getenv("APPLE_CLIENT_ID"),
        client_secret=os.getenv("APPLE_CLIENT_SECRET"),
        authorize_url="https://appleid.apple.com/auth/authorize",
        access_token_url="https://appleid.apple.com/auth/token",
        client_kwargs={
            "scope": "name email",
            "response_mode": "form_post"
        }
    )

    app.register_blueprint(auth_bp)


# ---------------- LOGIN PAGE ----------------

@auth_bp.route("/login")
def login():
    return render_template("login.html")


# ---------------- GOOGLE LOGIN ----------------

@auth_bp.route("/login/google")
def google_login():

    redirect_uri = url_for(
        "auth.google_callback",
        _external=True
    )

    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route("/login/google/callback")
def google_callback():

    try:
        token = oauth.google.authorize_access_token()

        user_info = token.get("userinfo")

        if not user_info:
            user_info = oauth.google.userinfo()

        session.clear()

        session["user"] = {
            "email": user_info["email"],
            "name": user_info.get("name", ""),
            "provider": "google"
        }

        return redirect("/")

    except Exception:
        current_app.logger.exception("Google login failed")
        flash("Google login failed. Please try again.", "error")
        return redirect(url_for("auth.login"))


# ---------------- APPLE LOGIN ----------------

@auth_bp.route("/login/apple")
def apple_login():

    redirect_uri = url_for(
        "auth.apple_callback",
        _external=True
    )

    return oauth.apple.authorize_redirect(redirect_uri)


@auth_bp.route("/login/apple/callback", methods=["POST", "GET"])
def apple_callback():

    try:
        token = oauth.apple.authorize_access_token()

        user_info = token.get("userinfo", {})

        session.clear()

        session["user"] = {
            "email": user_info.get("email", ""),
            "name": user_info.get("name", ""),
            "provider": "apple"
        }

        return redirect("/")

    except Exception:
        current_app.logger.exception("Apple login failed")
        flash("Apple login failed. Please try again.", "error")
        return redirect(url_for("auth.login"))


# ---------------- EMAIL LOGIN ----------------

@auth_bp.route("/login/email", methods=["POST"])
def email_login():

    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    # Connect this to your existing user database.
    # Do not accept a login until the stored password hash
    # has been checked against the submitted password.

    flash(
        "Email authentication needs to be connected to your user database.",
        "info"
    )

    return redirect(url_for("auth.login"))


# ---------------- LOGOUT ----------------

@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash("You have logged out.", "success")

    return redirect(url_for("auth.login"))
