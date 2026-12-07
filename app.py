"""Flask entry point: routes + authentication only. Analysis lives in analysis/."""
import json, logging, os, secrets
from pathlib import Path

import pandas as pd
from flask import (Flask, abort, flash, redirect, render_template, request,
                   send_from_directory, url_for)
from flask_login import (LoginManager, current_user, login_required, login_user, logout_user)
from flask_wtf.csrf import CSRFError, CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

try:  # optional: read SECRET_KEY from a local .env file (never committed)
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass

from analysis import AnalysisError, run_analysis
from analysis.config import CONFIG
from forms import LoginForm, RegisterForm
from models import User, db

BASE = Path(__file__).parent.resolve()
log = logging.getLogger("eds")
logging.basicConfig(level=logging.INFO)

app = Flask(__name__, instance_relative_config=True)
secret = os.environ.get("SECRET_KEY")
if not secret:
    secret = secrets.token_hex(32)
    log.warning("SECRET_KEY not set: using a temporary key (sessions reset on restart). See README.")
app.config.update(
    SECRET_KEY=secret,
    SQLALCHEMY_DATABASE_URI="sqlite:///" + str(Path(app.instance_path) / "app.db"),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
    WTF_CSRF_TIME_LIMIT=3600,
)
os.makedirs(app.instance_path, exist_ok=True)

db.init_app(app)
CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Please sign in to open the research dashboard."

with app.app_context():
    db.create_all()  # creates an EMPTY account database if none exists


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def load_results():
    p = BASE / "outputs" / "tables" / "results.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


@app.context_processor
def inject_cfg():
    return {"cfg": CONFIG}


# ---------------- public pages ----------------
@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html", results=load_results())


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        try:
            db.session.add(User(email=form.email.data, password=generate_password_hash(form.password.data)))
            db.session.commit()
        except Exception:
            db.session.rollback(); log.exception("registration failed")
            flash("Registration failed. Please try again.", "error")
            return render_template("register.html", form=form)
        flash("Account created. You can sign in now.", "ok")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("signed_out"))


@app.route("/signed-out")
def signed_out():
    if current_user.is_authenticated:  # direct visit while signed in must not fake a sign-out
        return redirect(url_for("dashboard"))
    return render_template("signout.html")


# ---------------- protected research views ----------------
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", r=load_results())


@app.route("/data")
@login_required
def data_view():
    r = load_results()
    preview = None
    p = BASE / "data" / "cleaned" / "cleaned_data.csv"
    if p.exists():
        preview = pd.read_csv(p).head(15).to_html(index=False, classes="tbl", border=0)
    return render_template("data.html", r=r, preview=preview)


@app.route("/run-analysis", methods=["POST"])
@login_required
def run_analysis_route():
    try:
        r = run_analysis(CONFIG, BASE)
        flash(f"Analysis complete: {r['cleaning']['final_rows']} valid observations "
              f"in {r['timing']['seconds']['total']} s.", "ok")
    except AnalysisError as e:  # expected file/column/empty-subset/insufficient-data problems
        log.warning("analysis error: %s", e)
        flash(f"Analysis could not run: {e}", "error")
    except Exception:
        log.exception("unexpected analysis failure")
        flash("Unexpected error while running the analysis. See the server log for details.", "error")
    return redirect(url_for("dashboard"))


@app.route("/outputs/<path:filename>")
@login_required
def outputs_file(filename):
    top = filename.split("/")[0]
    if top not in {"static", "animations", "tables"}:
        abort(404)
    return send_from_directory(BASE / "outputs", filename)


# ---------------- error handling (no exception pages) ----------------
@app.errorhandler(CSRFError)
def csrf_error(e):
    flash("Your form expired. Please try again.", "error")
    return redirect(request.referrer or url_for("login"))


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, msg="That page doesn't exist."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, msg="Something went wrong on our side."), 500


if __name__ == "__main__":
    app.run(debug=False)
