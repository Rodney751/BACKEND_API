import sqlite3
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# CONNECT TO DATABASE AND CREATE CURSOR
conn = sqlite3.connect("bmw_cars.db")
cursor = conn.cursor()

# CREATE TABLE IF NOT EXISTS cars
cursor.execute('''
CREATE TABLE IF NOT EXISTS cars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model TEXT NOT NULL,
    engine TEXT NOT NULL,
    hp INTEGER NOT NULL,
    price TEXT NOT NULL
)
''')
conn.commit()

# FUNCTIONS TO MANAGE BMW CARS
def add_car(model, engine, hp, price):
    cursor.execute("INSERT INTO cars (model, engine, hp, price) VALUES (?, ?, ?, ?)",
                   (model, engine, hp, price))
    conn.commit()
    print(f"Added {model}.")

def view_cars():
    cursor.execute("SELECT * FROM cars")
    rows = cursor.fetchall()
    print("\n--- BMW Cars ---")
    for row in rows:
        print(f"ID: {row[0]}, Model: {row[1]}, Engine: {row[2]}, HP: {row[3]}, Price: {row[4]}")
    print("----------------\n")

def update_car_price(car_id, new_price):
    cursor.execute("UPDATE cars SET price = ? WHERE id = ?", (new_price, car_id))
    conn.commit()
    print(f"Updated car ID {car_id} price to {new_price}.")

def delete_car(car_id):
    cursor.execute("DELETE FROM cars WHERE id = ?", (car_id,))
    conn.commit()
    print(f"Deleted car ID {car_id}.")

# Add some BMW cars
add_car("M5 Competition", "4.4L Twin-Turbo V8", 617, "KSH 18,000,000")
add_car("M8 Coupe", "4.4L Twin-Turbo V8", 617, "KSH 20,000,000")
add_car("M2 Competition", "3.0L Turbo Inline-6", 405, "KSH 12,000,000")
add_car("M3 GTR (E46)", "4.0L Naturally Aspirated V8", 420, "Collector Edition")

# View all cars
view_cars()

# Update price of M2 (ID 3)
update_car_price(3, "KSH 13,000,000")
view_cars()

# Delete a car (M3 GTR, ID 4)
delete_car(4)
view_cars()

# Close connection
conn.close()
if __name__ == '__main__':
    app.run(debug=True)