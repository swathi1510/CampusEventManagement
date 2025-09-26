from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB = "campus_events.db"

# ----------------- DB Setup -----------------
def init_db():
    with sqlite3.connect(DB, timeout=5) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        c = conn.cursor()

        # College
        c.execute("""
        CREATE TABLE IF NOT EXISTS College (
            college_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT
        )
        """)

        # Student
        c.execute("""
        CREATE TABLE IF NOT EXISTS Student (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT UNIQUE,
            email TEXT UNIQUE,
            college_id INTEGER,
            FOREIGN KEY(college_id) REFERENCES College(college_id)
        )
        """)

        # Event
        c.execute("""
        CREATE TABLE IF NOT EXISTS Event (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT,
            date TEXT,
            status TEXT DEFAULT 'active',
            college_id INTEGER,
            FOREIGN KEY(college_id) REFERENCES College(college_id)
        )
        """)

        # Registration
        c.execute("""
        CREATE TABLE IF NOT EXISTS Registration (
            registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            event_id INTEGER,
            UNIQUE(student_id, event_id),
            FOREIGN KEY(student_id) REFERENCES Student(student_id),
            FOREIGN KEY(event_id) REFERENCES Event(event_id)
        )
        """)

        # Attendance
        c.execute("""
        CREATE TABLE IF NOT EXISTS Attendance (
            attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            event_id INTEGER,
            attended INTEGER DEFAULT 1 CHECK(attended IN (0,1)),
            UNIQUE(student_id, event_id),
            FOREIGN KEY(student_id) REFERENCES Student(student_id),
            FOREIGN KEY(event_id) REFERENCES Event(event_id)
        )
        """)

        # Feedback
        c.execute("""
        CREATE TABLE IF NOT EXISTS Feedback (
            feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            event_id INTEGER,
            rating INTEGER CHECK(rating BETWEEN 1 AND 5),
            comment TEXT,
            UNIQUE(student_id, event_id),
            FOREIGN KEY(student_id) REFERENCES Student(student_id),
            FOREIGN KEY(event_id) REFERENCES Event(event_id)
        )
        """)

# Initialize DB
init_db()

# ----------------- Helper -----------------
def query_db(query, args=(), one=False):
    try:
        with sqlite3.connect(DB, timeout=5) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            c = conn.cursor()
            c.execute(query, args)
            rv = c.fetchall()
        return (rv[0] if rv else None) if one else rv
    except sqlite3.IntegrityError as e:
        raise e
    except sqlite3.OperationalError as e:
        raise e

# ----------------- College APIs -----------------
@app.route("/colleges", methods=["POST"])
def add_college():
    data = request.json
    try:
        with sqlite3.connect(DB) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO College (name, location) VALUES (?, ?)",
                      (data["name"], data.get("location", "")))
            college_id = c.lastrowid
        return jsonify({"message": "College added", "college_id": college_id}), 201
    except sqlite3.IntegrityError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/colleges", methods=["GET"])
def get_colleges():
    rows = query_db("SELECT * FROM College")
    return jsonify([{"college_id": r[0], "name": r[1], "location": r[2]} for r in rows])

# ----------------- Student APIs -----------------
@app.route("/students", methods=["POST"])
def add_student():
    data = request.json
    try:
        with sqlite3.connect(DB) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO Student (name, roll_no, email, college_id) VALUES (?,?,?,?)",
                      (data["name"], data["roll_no"], data["email"], data["college_id"]))
            student_id = c.lastrowid
        return jsonify({"message": "Student added", "student_id": student_id}), 201
    except sqlite3.IntegrityError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/students", methods=["GET"])
def get_students():
    rows = query_db("SELECT * FROM Student")
    return jsonify([{"student_id": r[0], "name": r[1], "roll_no": r[2], "email": r[3], "college_id": r[4]} for r in rows])

# ----------------- Event APIs -----------------
@app.route("/events", methods=["POST"])
def create_event():
    data = request.json
    try:
        with sqlite3.connect(DB) as conn:
            c = conn.cursor()
            c.execute("INSERT INTO Event (name, type, date, college_id) VALUES (?,?,?,?)",
                      (data["name"], data["type"], data["date"], data["college_id"]))
            event_id = c.lastrowid
        return jsonify({"message": "Event created", "event_id": event_id}), 201
    except sqlite3.IntegrityError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/events", methods=["GET"])
def get_events():
    event_type = request.args.get("type")
    query = "SELECT * FROM Event"
    args = ()
    if event_type:
        query += " WHERE type = ?"
        args = (event_type,)
    rows = query_db(query, args)
    return jsonify([{"event_id": r[0], "name": r[1], "type": r[2], "date": r[3], "status": r[4], "college_id": r[5]} for r in rows])

# ----------------- Registration -----------------
@app.route("/register", methods=["POST"])
def register_student():
    data = request.json
    try:
        query_db("INSERT INTO Registration (student_id, event_id) VALUES (?,?)",
                 (data["student_id"], data["event_id"]))
        return jsonify({"message": "Student registered"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Already registered or invalid student/event"}), 400

@app.route("/registrations", methods=["GET"])
def get_registrations():
    rows = query_db("""
        SELECT r.registration_id, s.name as student_name, e.name as event_name
        FROM Registration r
        JOIN Student s ON r.student_id = s.student_id
        JOIN Event e ON r.event_id = e.event_id
    """)
    return jsonify([{"registration_id": r[0], "student_name": r[1], "event_name": r[2]} for r in rows])

# ----------------- Attendance -----------------
@app.route("/attendance", methods=["POST"])
def mark_attendance():
    data = request.json
    try:
        query_db("INSERT INTO Attendance (student_id, event_id, attended) VALUES (?,?,?)",
                 (data["student_id"], data["event_id"], 1))
        return jsonify({"message": "Attendance marked"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Attendance already marked or invalid student/event"}), 400

# ----------------- Feedback -----------------
@app.route("/feedback", methods=["POST"])
def give_feedback():
    data = request.json
    try:
        query_db("INSERT INTO Feedback (student_id, event_id, rating, comment) VALUES (?,?,?,?)",
                 (data["student_id"], data["event_id"], data["rating"], data.get("comment", "")))
        return jsonify({"message": "Feedback submitted"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid student/event or duplicate feedback"}), 400

# ----------------- Reports -----------------
@app.route("/reports/popularity")
def report_popularity():
    event_type = request.args.get("type")
    query = """
    SELECT e.name, COUNT(r.student_id) as total_registrations
    FROM Event e
    LEFT JOIN Registration r ON e.event_id = r.event_id
    WHERE e.status='active'
    """
    args = ()
    if event_type:
        query += " AND e.type = ?"
        args = (event_type,)
    query += " GROUP BY e.event_id ORDER BY total_registrations DESC"
    rows = query_db(query, args)
    return jsonify([{"event_name": r[0], "total_registrations": r[1]} for r in rows])

@app.route("/reports/student/<int:student_id>")
def report_student(student_id):
    rows = query_db("""
    SELECT e.name, a.attended
    FROM Attendance a
    JOIN Event e ON a.event_id = e.event_id
    WHERE a.student_id = ?
    """, (student_id,))
    return jsonify([{"event_name": r[0], "attended": r[1]} for r in rows])

@app.route("/reports/top-students")
def report_top_students():
    rows = query_db("""
    SELECT s.name, COUNT(a.event_id) as events_attended
    FROM Student s
    JOIN Attendance a ON s.student_id = a.student_id AND a.attended = 1
    GROUP BY s.student_id
    ORDER BY events_attended DESC
    LIMIT 3
    """)
    return jsonify([{"student_name": r[0], "events_attended": r[1]} for r in rows])

# ----------------- Home -----------------
@app.route("/")
def home():
    return jsonify({"message": "Campus Event Management API is running!"})

# ----------------- Run -----------------
if __name__ == "__main__":
    app.run(debug=True)
