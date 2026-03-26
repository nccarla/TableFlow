import os

import requests as http
from flask import (
    Flask, render_template, request, redirect, url_for, session, flash,
)

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = "frontend_secret_key"
API = os.getenv("API_BASE_URL", "http://localhost:8000")


def auth_headers():
    token = session.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def get_error_detail(r, default="Something went wrong"):
    try:
        data = r.json()
        return str(data.get("detail", default))
    except Exception:
        return default


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        payload = {
            "username": request.form["username"],
            "email": request.form["email"],
            "password": request.form["password"],
            "full_name": request.form.get("full_name") or None,
        }
        r = http.post(f"{API}/auth/register", json=payload)
        if r.status_code == 201:
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
        flash(get_error_detail(r, "Registration failed"), "danger")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        payload = {
            "username": request.form["username"],
            "password": request.form["password"],
        }
        r = http.post(f"{API}/auth/login", json=payload)
        if r.status_code == 200:
            data = r.json()
            session["token"] = data["access_token"]
            session["username"] = request.form["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid credentials", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    if not session.get("token"):
        return redirect(url_for("login"))
    r = http.get(f"{API}/orders/mine", headers=auth_headers())
    orders = r.json() if r.status_code == 200 else []
    return render_template("dashboard.html", orders=orders)


@app.route("/menu")
def menu():
    if not session.get("token"):
        return redirect(url_for("login"))
    r = http.get(f"{API}/menu/all", headers=auth_headers())
    items = r.json() if r.status_code == 200 else []
    return render_template("menu.html", items=items)


@app.route("/menu/add", methods=["GET", "POST"])
def add_menu_item():
    if not session.get("token"):
        return redirect(url_for("login"))
    if request.method == "POST":
        payload = {
            "name": request.form["name"],
            "description": request.form.get("description") or None,
            "price": float(request.form["price"]),
            "category": request.form["category"],
            "is_available": "is_available" in request.form,
        }
        r = http.post(f"{API}/menu/", json=payload, headers=auth_headers())
        if r.status_code == 201:
            flash("Menu item added!", "success")
            return redirect(url_for("menu"))
        flash(get_error_detail(r, "Failed to add item"), "danger")
    return render_template("add_menu_item.html")


@app.route("/menu/<int:item_id>/toggle", methods=["POST"])
def toggle_menu_item(item_id):
    if not session.get("token"):
        return redirect(url_for("login"))
    http.patch(f"{API}/menu/{item_id}/toggle", headers=auth_headers())
    return redirect(url_for("menu"))


@app.route("/orders")
def orders():
    if not session.get("token"):
        return redirect(url_for("login"))
    r = http.get(f"{API}/orders/", headers=auth_headers())
    all_orders = r.json() if r.status_code == 200 else []
    return render_template("orders.html", orders=all_orders)


@app.route("/orders/new", methods=["GET", "POST"])
def new_order():
    if not session.get("token"):
        return redirect(url_for("login"))
    if request.method == "POST":
        items = []
        item_ids = request.form.getlist("menu_item_id")
        for mid in item_ids:
            qty = request.form.get(f"quantity_{mid}", "1")
            qty = int(qty) if qty and int(qty) > 0 else 1
            items.append({"menu_item_id": int(mid), "quantity": qty})
        payload = {
            "table_number": int(request.form["table_number"]),
            "notes": request.form.get("notes") or None,
            "items": items,
        }
        r = http.post(f"{API}/orders/", json=payload, headers=auth_headers())
        if r.status_code == 201:
            flash("Order placed successfully!", "success")
            return redirect(url_for("dashboard"))
        flash(get_error_detail(r, "Some items are unavailable or missing"), "danger")
    r = http.get(f"{API}/menu/", headers=auth_headers())
    menu_items = r.json() if r.status_code == 200 else []
    return render_template("new_order.html", menu_items=menu_items)


@app.route("/orders/<int:order_id>/status", methods=["POST"])
def update_order_status(order_id):
    if not session.get("token"):
        return redirect(url_for("login"))
    new_status = request.form["status"]
    r = http.patch(
        f"{API}/orders/{order_id}/status",
        json={"status": new_status},
        headers=auth_headers(),
    )
    if r.status_code == 422:
        flash("Invalid status transition", "danger")
    return redirect(url_for("orders"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
