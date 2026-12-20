
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import uuid
from datetime import datetime

app = Flask(__name__, template_folder="Templates", static_folder="static")
app.secret_key = os.environ.get("SECRET_KEY", "ticket-ai-local-development-key")

DATABASE = os.path.join(os.path.dirname(__file__), "ticketai.db")


# ---------------- DATABASE ----------------

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS customer_tickets (
            id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'New',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    connection.commit()
    connection.close()


initialize_database()


# ---------------- SAMPLE MANAGEMENT TICKETS ----------------

tickets = [
    {
        "id": "TKT-1024",
        "title": "Unable to access account",
        "description": "Authentication failure after password reset.",
        "category": "Technical Support",
        "department": "IT Support",
        "priority": "High",
        "status": "New",
        "confidence": 94
    },
    {
        "id": "TKT-1025",
        "title": "Payment receipt missing",
        "description": "Customer has not received the payment receipt.",
        "category": "Billing",
        "department": "Finance",
        "priority": "Medium",
        "status": "New",
        "confidence": 89
    },
    {
        "id": "TKT-1018",
        "title": "Application keeps crashing",
        "description": "App closes unexpectedly during checkout.",
        "category": "Technical Support",
        "department": "IT Support",
        "priority": "High",
        "status": "In Progress",
        "confidence": 91
    },
    {
        "id": "TKT-1019",
        "title": "Update contact information",
        "description": "Customer requested a profile update.",
        "category": "Account",
        "department": "Customer Care",
        "priority": "Low",
        "status": "In Progress",
        "confidence": 96
    },
    {
        "id": "TKT-1015",
        "title": "Duplicate refund request",
        "description": "Similar ticket detected. Human verification needed.",
        "category": "Billing",
        "department": "Finance",
        "priority": "Medium",
        "status": "AI Review",
        "confidence": 86
    },
    {
        "id": "TKT-1009",
        "title": "Unable to download invoice",
        "description": "Invoice access restored successfully.",
        "category": "Billing",
        "department": "Finance",
        "priority": "Low",
        "status": "Resolved",
        "confidence": 98
    }
]


# ---------------- AUTHENTICATION ----------------

def login_required():
    return "user_id" in session


def get_customer_tickets(user_id):
    connection = get_db()

    customer_tickets = connection.execute("""
        SELECT * FROM customer_tickets
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,)).fetchall()

    connection.close()
    return customer_tickets


# ---------------- HOMEPAGE ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- SIGNUP ----------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 8:
            return render_template(
                "signup.html",
                error="Enter all details. Password must have at least 8 characters."
            )

        connection = get_db()

        try:
            cursor = connection.execute(
                """
                INSERT INTO users (name, email, password)
                VALUES (?, ?, ?)
                """,
                (name, email, generate_password_hash(password))
            )

            connection.commit()

            session["user_id"] = cursor.lastrowid
            session["user_name"] = name
            return redirect(url_for("customer_dashboard"))

        except sqlite3.IntegrityError:
            return render_template(
                "signup.html",
                error="This email is already registered."
            )

        finally:
            connection.close()

    return render_template("signup.html")


# ---------------- LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db()

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("customer_dashboard"))

        return render_template(
            "login.html",
            error="Incorrect email or password."
        )

    return render_template("login.html")


# ---------------- CUSTOMER DASHBOARD ----------------

@app.route("/customer-dashboard")
def customer_dashboard():
    if not login_required():
        return redirect(url_for("login"))

    customer_tickets = get_customer_tickets(session["user_id"])

    total_tickets = len(customer_tickets)

    resolved_tickets = sum(
        ticket["status"] == "Resolved"
        for ticket in customer_tickets
    )

    pending_tickets = total_tickets - resolved_tickets

    recent_tickets = customer_tickets[:5]

    return render_template(
        "customer_dashboard.html",
        total_tickets=total_tickets,
        pending_tickets=pending_tickets,
        resolved_tickets=resolved_tickets,
        recent_tickets=recent_tickets
    )


# ---------------- RAISE A TICKET ----------------

@app.route("/raise-ticket", methods=["GET", "POST"])
def raise_ticket():
    if not login_required():
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()

        allowed_categories = [
            "Technical Issue",
            "Account Issue",
            "Payment Issue",
            "General Enquiry",
            "Other"
        ]

        if not title or not description or category not in allowed_categories:
            flash("Please enter all the required ticket details.")
            return redirect(url_for("raise_ticket"))

        ticket_id = "TKT-" + uuid.uuid4().hex[:8].upper()

        connection = get_db()

        connection.execute("""
            INSERT INTO customer_tickets
            (id, user_id, title, description, category, priority, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticket_id,
            session["user_id"],
            title,
            description,
            category,
            "Medium",
            "New",
            datetime.now().strftime("%d-%m-%Y %H:%M")
        ))

        connection.commit()
        connection.close()

        flash("Your ticket has been submitted successfully!")
        return redirect(url_for("my_tickets"))

    return render_template("raise_ticket.html")


# ---------------- MY TICKETS ----------------

@app.route("/my-tickets")
def my_tickets():
    if not login_required():
        return redirect(url_for("login"))

    customer_tickets = get_customer_tickets(session["user_id"])

    return render_template(
        "my_tickets.html",
        tickets=customer_tickets
    )


# ---------------- EXISTING MANAGEMENT DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():
    if not login_required():
        return redirect(url_for("login"))

    stats = {
        "total": len(tickets),
        "resolved": sum(t["status"] == "Resolved" for t in tickets),
        "pending": sum(t["status"] != "Resolved" for t in tickets),
        "high": sum(t["priority"] == "High" for t in tickets)
    }

    return render_template(
        "dashboard.html",
        stats=stats,
        tickets=tickets,
        user_name=session.get("user_name", "User")
    )


# ---------------- EXISTING TICKET PANEL ----------------

@app.route("/ticket-panel")
def ticket_panel():
    if not login_required():
        return redirect(url_for("login"))

    ticket_id = request.args.get("id", "TKT-1024")

    ticket = next(
        (t for t in tickets if t["id"] == ticket_id),
        tickets[0]
    )

    return render_template("ticket_panel.html", ticket=ticket)


# ---------------- UPDATE EXISTING SAMPLE TICKET ----------------

@app.route("/update-ticket/<ticket_id>", methods=["POST"])
def update_ticket(ticket_id):
    if not login_required():
        return redirect(url_for("login"))

    new_status = request.form.get("status")

    allowed = ["New", "In Progress", "AI Review", "Resolved"]

    if new_status in allowed:
        for ticket in tickets:
            if ticket["id"] == ticket_id:
                ticket["status"] = new_status
                break

    return redirect(url_for("ticket_panel", id=ticket_id))


# ---------------- SMART QUEUES ----------------

@app.route("/queue")
def queue():
    if not login_required():
        return redirect(url_for("login"))

    return render_template("queue.html", tickets=tickets)


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

