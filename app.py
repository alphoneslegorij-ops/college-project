
from flask import Flask, render_template, request, redirect, url_for, session
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "smartbus_demo_secret"

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["smartbus_db"]
users = db["users"]

# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Register
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if password != confirm_password:
            return "Passwords do not match!"

        if users.find_one({"email": email}):
            return "Email already registered!"

        user = {
            "name": name,
            "email": email,
            "password": generate_password_hash(password)
        }

        users.insert_one(user)

        return """
        <h2>Registration Successful!</h2>
        <p>Your account has been created successfully.</p>
        <a href="/login">Go to Login</a>
        """

    return render_template("register.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").lower()
        password = request.form.get("password", "")

        user = users.find_one({"email": email})

        if user and check_password_hash(user["password"], password):

            session["user"] = user["name"]

            return redirect(url_for("dashboard"))

        return "Invalid email or password!"

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")


# Bus Tracking Page
@app.route("/bus_tracking")
def bus_tracking():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("bus_tracking.html")


# Crowd Monitoring Page
@app.route("/crowd_monitoring")
def crowd_monitoring():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("crowd_monitoring.html")


if __name__ == "__main__":
    app.run(debug=True)
