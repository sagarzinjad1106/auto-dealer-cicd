import os
import psycopg2
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AutoCare Pro | Vehicle Service & History Tracker</title>
    <link href="https://googleapis.com" rel="stylesheet">
    <style>
        :root {
            --primary: #2563eb;
            --primary-dark: #1d4ed8;
            --bg: #f1f5f9;
            --card-bg: #ffffff;
            --text-main: #0f172a;
            --text-muted: #64748b;
            --border: #e2e8f0;
            --success-bg: #dcfce7;
            --success-text: #166534;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
            font-family: 'Inter', sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            line-height: 1.6;
        }

        /* Top Navbar */
        .navbar {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: white;
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }

        .navbar h1 {
            font-size: 1.35rem;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .status-pill {
            background: rgba(34, 197, 94, 0.2);
            color: #4ade80;
            padding: 4px 12px;
            border-radius: 9999px;
            font-size: 0.8rem;
            font-weight: 600;
            border: 1px solid rgba(74, 222, 128, 0.3);
        }

        /* Main Container */
        .container {
            max-width: 900px;
            margin: 2.5rem auto;
            padding: 0 1.5rem;
            display: grid;
            grid-template-columns: 1fr 1.4fr;
            gap: 2rem;
        }

        @media (max-width: 768px) {
            .container { grid-template-columns: 1fr; }
        }

        /* Cards */
        .panel {
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1.75rem;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
            border: 1px solid var(--border);
            height: fit-content;
        }

        .panel h2 {
            font-size: 1.15rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
            color: var(--text-main);
        }

        .panel p.subtitle {
            font-size: 0.85rem;
            color: var(--text-muted);
            margin-bottom: 1.25rem;
        }

        /* Form Elements */
        .form-group { margin-bottom: 1rem; }

        label {
            display: block;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 0.4rem;
            color: #334155;
        }

        input, select {
            width: 100%;
            padding: 0.7rem 0.9rem;
            border: 1px solid var(--border);
            border-radius: 8px;
            font-size: 0.95rem;
            font-family: inherit;
            transition: border-color 0.2s, box-shadow 0.2s;
            background-color: #f8fafc;
        }

        input:focus, select:focus {
            outline: none;
            border-color: var(--primary);
            background-color: #ffffff;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15);
        }

        button {
            width: 100%;
            padding: 0.8rem;
            background-color: var(--primary);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 0.95rem;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.2s, transform 0.1s;
            margin-top: 0.5rem;
        }

        button:hover { background-color: var(--primary-dark); }
        button:active { transform: scale(0.99); }

        /* Booking List */
        .booking-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.25rem;
        }

        .count-badge {
            background: #e0e7ff;
            color: #3730a3;
            font-size: 0.8rem;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
        }

        .booking-card {
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.85rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #ffffff;
            transition: transform 0.15s, box-shadow 0.15s;
        }

        .booking-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 12px rgba(0, 0, 0, 0.05);
        }

        .vehicle-info strong {
            display: block;
            font-size: 1rem;
            color: var(--text-main);
            letter-spacing: 0.5px;
        }

        .vehicle-info span {
            font-size: 0.85rem;
            color: var(--text-muted);
        }

        .status-badge {
            background-color: var(--success-bg);
            color: var(--success-text);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }

        .empty-state {
            text-align: center;
            padding: 2.5rem 1rem;
            color: var(--text-muted);
            background: #f8fafc;
            border-radius: 8px;
            border: 1px dashed var(--border);
        }

        footer {
            text-align: center;
            padding: 1.5rem;
            font-size: 0.8rem;
            color: var(--text-muted);
        }
    </style>
</head>
<body>

    <nav class="navbar">
        <h1>AutoCare Pro <span style="font-weight: 400; font-size: 0.95rem; opacity: 0.8;">| Service Tracker</span></h1>
        <span class="status-pill">● Cloud Production Live</span>
    </nav>

    <div class="container">
        <!-- Left Panel: Booking Form -->
        <div class="panel">
            <h2>Book Vehicle Service</h2>
            <p class="subtitle">Schedule maintenance & track service history</p>
            <form method="POST" action="/book">
                <div class="form-group">
                    <label for="vehicle_no">Registration Number</label>
                    <input type="text" id="vehicle_no" name="vehicle_no" placeholder="e.g. MH-12-AB-1234" required>
                </div>
                <div class="form-group">
                    <label for="service_type">Service Package</label>
                    <select id="service_type" name="service_type" required>
                        <option value="" disabled selected>Select service type...</option>
                        <option value="Full Periodic Maintenance">Full Periodic Maintenance</option>
                        <option value="Synthetic Oil & Filter Change">Synthetic Oil & Filter Change</option>
                        <option value="Brake & Suspension Inspection">Brake & Suspension Inspection</option>
                        <option value="Engine Diagnostics & AC Service">Engine Diagnostics & AC Service</option>
                        <option value="Wheel Alignment & Balancing">Wheel Alignment & Balancing</option>
                    </select>
                </div>
                <button type="submit">+ Confirm Service Booking</button>
            </form>
        </div>

        <!-- Right Panel: Service History -->
        <div class="panel">
            <div class="booking-header">
                <div>
                    <h2>Service History & Queue</h2>
                    <p class="subtitle" style="margin-bottom: 0;">Real-time records synced with AWS RDS</p>
                </div>
                <span class="count-badge">{{ bookings|length }} Records</span>
            </div>

            {% for b in bookings %}
                <div class="booking-card">
                    <div class="vehicle-info">
                        <strong>{{ b[1] }}</strong>
                        <span>{{ b[2] }}</span>
                    </div>
                    <span class="status-badge">✓ {{ b[3] }}</span>
                </div>
            {% else %}
                <div class="empty-state">
                    <p><strong>No service bookings found</strong></p>
                    <p style="font-size: 0.85rem; margin-top: 4px;">Use the form on the left to schedule the first vehicle.</p>
                </div>
            {% endfor %}
        </div>
    </div>

    <footer>
        Auto Component Manufacturing Division • Deployed via GitHub Actions CI/CD on AWS ECS Fargate
    </footer>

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
