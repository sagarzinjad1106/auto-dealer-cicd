import os
import psycopg2
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Auto Dealer - Vehicle Service Booking</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 40px auto; padding: 20px; }
        input, button { width: 100%; padding: 10px; margin: 8px 0; }
        button { background-color: #0066cc; color: white; border: none; cursor: pointer; }
        .card { border: 1px solid #ddd; padding: 10px; margin-top: 10px; border-radius: 5px; }
    </style>
</head>
<body>
    <h2>Auto Dealer Vehicle Service Tracker</h2>
    <form method="POST" action="/book">
        <input type="text" name="vehicle_no" placeholder="Vehicle Number (e.g. MH-12-AB-1234)" required>
        <input type="text" name="service_type" placeholder="Service Type (e.g. Oil Change, Full Service)" required>
        <button type="submit">Book Service</button>
    </form>
    <h3>Recent Bookings</h3>
    {% for b in bookings %}
        <div class="card">
            <strong>{{ b[1] }}</strong> - {{ b[2] }} ({{ b[3] }})
        </div>
    {% else %}
        <p>No bookings yet.</p>
    {% endfor %}
</body>
</html>
"""


def get_db_connection():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        return None
    return psycopg2.connect(db_url)


def init_db():
    conn = get_db_connection()
    if conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id SERIAL PRIMARY KEY,
                vehicle_no VARCHAR(50) NOT NULL,
                service_type VARCHAR(100) NOT NULL,
                status VARCHAR(50) DEFAULT 'Scheduled'
            );
        """)
        conn.commit()
        cur.close()
        conn.close()


@app.route("/", methods=["GET"])
def index():
    bookings = []
    conn = get_db_connection()
    if conn:
        init_db()
        cur = conn.cursor()
        cur.execute("SELECT id, vehicle_no, service_type, status FROM bookings ORDER BY id DESC;")
        bookings = cur.fetchall()
        cur.close()
        conn.close()
    return render_template_string(HTML_TEMPLATE, bookings=bookings)


@app.route("/book", methods=["POST"])
def book_service():
    vehicle_no = request.form.get("vehicle_no")
    service_type = request.form.get("service_type")
    conn = get_db_connection()
    if conn:
        init_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO bookings (vehicle_no, service_type) VALUES (%s, %s);",
            (vehicle_no, service_type)
        )
        conn.commit()
        cur.close()
        conn.close()
    return index()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
