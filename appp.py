from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# Upload folder
app.config["UPLOAD_FOLDER"] = "static/images"

# Create folder if it does not exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# DATABASE CONNECTION
def get_connection():
    connection = sqlite3.connect("sokogarden.db")
    connection.row_factory = sqlite3.Row
    return connection


# CREATE TABLES AUTOMATICALLY
def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        passwrd TEXT,
        email TEXT,
        phone TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products_details (
        product_id INTEGER PRIMARY KEY AUTOINCREMENT,
        products_name TEXT,
        product_description TEXT,
        product_cost REAL,
        product_photo TEXT
    )
    """)

    connection.commit()
    connection.close()


# ---------------- SIGNUP ----------------
@app.route("/api/signup", methods=["POST"])
def signup():

    username = request.form["username"]
    password = request.form["passwrd"]
    email = request.form["email"]
    phone = request.form["phone"]

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO users (username, passwrd, email, phone) VALUES (?, ?, ?, ?)",
        (username, password, email, phone)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "message": "User registered successfully"
    })


# ---------------- LOGIN ----------------
@app.route("/api/signin", methods=["POST"])
def signin():

    email = request.form["email"]
    password = request.form["passwrd"]

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=? AND passwrd=?",
        (email, password)
    )

    user = cursor.fetchone()
    connection.close()

    if user is None:
        return jsonify({
            "message": "LOGIN FAILED"
        })

    return jsonify({
        "message": "LOGIN SUCCESS",
        "user": dict(user)
    })


# ---------------- ADD PRODUCT ----------------
@app.route("/api/addproduct", methods=["POST"])
def addproduct():

    product_name = request.form["product_name"]
    product_description = request.form["product_description"]
    product_cost = request.form["product_cost"]

    photo = request.files["product_photo"]

    filename = photo.filename
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    photo.save(filepath)

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO products_details
    (products_name, product_description, product_cost, product_photo)
    VALUES (?, ?, ?, ?)
    """, (product_name, product_description, product_cost, filename))

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Product added successfully"
    })


# ---------------- VIEW PRODUCTS ----------------
@app.route("/api/products", methods=["GET"])
def products():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM products_details")

    products = cursor.fetchall()

    connection.close()

    result = []

    for p in products:
        result.append(dict(p))

        return jsonify(result)

# CREATE DATABASE TABLES
create_tables()


# RUN FLASK APP
if __name__ == "__main__":
    app.run(debug=True)