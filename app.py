
from flask import Flask, render_template, request, redirect, url_for, flash, session
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import IntegrityError
from urllib.parse import urlparse
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "temporary-local-key")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# Database connection - Supabase PostgreSQL
def get_db_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured.")

    # Safe database diagnostics (password is never printed)
    parsed_url = urlparse(database_url.replace("[", "").replace("]", ""))

    print("DB HOST:", parsed_url.hostname)
    print("DB USER:", parsed_url.username)
    print("DB NAME:", parsed_url.path)

    return psycopg2.connect(
        database_url,
        sslmode="require",
        cursor_factory=RealDictCursor
    )


# Create users table automatically
def init_db():
    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id BIGSERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            """)

        conn.commit()

    finally:
        conn.close()


# Initialize database
init_db()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Signup page
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill all fields.")
            return redirect(url_for("signup"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("signup"))

        hashed_password = generate_password_hash(password)
        conn = get_db_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (%s, %s, %s)
                    """,
                    (name, email, hashed_password)
                )

            conn.commit()
            flash("Signup successful! Please login.")
            return redirect(url_for("login"))

        except IntegrityError:
            conn.rollback()
            flash("This email is already registered.")
            return redirect(url_for("signup"))

        finally:
            conn.close()

    return render_template("signup.html")


# Login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM users WHERE email = %s",
                    (email,)
                )
                user = cursor.fetchone()

        finally:
            conn.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            flash("Login successful!")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")
        return redirect(url_for("login"))

    return render_template("login.html")


# Dashboard page
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please login to access your dashboard.")
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        user={"name": session["user_name"]}
    )


# Logout
@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out successfully.")
    return redirect(url_for("login"))


# Python course
@app.route("/python")
def python():
    if "user_id" not in session:
        flash("Please login to access courses.")
        return redirect(url_for("login"))
    return render_template("python.html")


# HTML course
@app.route("/html")
def html():
    if "user_id" not in session:
        flash("Please login to access courses.")
        return redirect(url_for("login"))
    return render_template("html.html")


# AI course
@app.route("/ai")
def ai():
    if "user_id" not in session:
        flash("Please login to access courses.")
        return redirect(url_for("login"))
    return render_template("ai.html")


# Machine Learning course
@app.route("/ml")
def ml():
    if "user_id" not in session:
        flash("Please login to access courses.")
        return redirect(url_for("login"))
    return render_template("ml.html")


# Data Science course
@app.route("/data")
def data():
    if "user_id" not in session:
        flash("Please login to access courses.")
        return redirect(url_for("login"))
    return render_template("data.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
