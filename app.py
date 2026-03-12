from flask import Flask, render_template, request, redirect
import mysql.connector
from datetime import date

app = Flask(__name__)
app.secret_key = "mysecret123"

# -------------------- MySQL Connection --------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="ssmpl",  # your MySQL password
    database="university_event_db"
)
cursor = db.cursor()

# -------------------- ROUTES --------------------

# Login
@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        cursor.execute("SELECT * FROM university_admins WHERE username=%s AND password=%s", (username, password))
        admin = cursor.fetchone()
        if admin:
            return redirect('/dashboard')
        else:
            return render_template('login.html', error="Invalid Credentials")
    return render_template('login.html')

# Dashboard
@app.route('/dashboard')
def dashboard():
    cursor.execute("SELECT COUNT(*) FROM university_events")
    total_events = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM university_students")
    total_students = cursor.fetchone()[0]

    today = date.today()
    cursor.execute("SELECT COUNT(*) FROM university_events WHERE event_date >= %s", (today,))
    upcoming_events = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM university_event_registrations")
    recent_regs = cursor.fetchone()[0]

    return render_template('index.html',
                           total_events=total_events,
                           total_students=total_students,
                           upcoming_events=upcoming_events,
                           recent_regs=recent_regs)

# Add Event
@app.route('/add_event', methods=['GET','POST'])
def add_event():
    if request.method=='POST':
        name = request.form['event_name']
        date_ = request.form['event_date']
        desc = request.form['description']
        cursor.execute(
            "INSERT INTO university_events (event_name,event_date,description) VALUES (%s,%s,%s)",
            (name, date_, desc)
        )
        db.commit()
        return redirect('/dashboard')
    return render_template('add_event.html')

# View Events
@app.route('/view_events')
def view_events():
    cursor.execute("SELECT * FROM university_events")
    events = cursor.fetchall()
    return render_template('view_events.html', events=events)

# Delete Event
@app.route('/delete_event/<int:id>')
def delete_event(id):
    cursor.execute("DELETE FROM university_events WHERE event_id=%s",(id,))
    db.commit()
    return redirect('/view_events')

# Register Student
@app.route('/register_student', methods=['GET','POST'])
def register_student():
    if request.method=='POST':
        name = request.form['name']
        email = request.form['email']
        dept = request.form['department']
        cursor.execute(
            "INSERT INTO university_students (student_name, student_email, department) VALUES (%s,%s,%s)",
            (name,email,dept)
        )
        db.commit()
        return redirect('/dashboard')
    return render_template('register_student.html')

# Register for Event
@app.route('/register_event', methods=['GET','POST'])
def register_event():
    if request.method=='POST':
        student_id = request.form['student_id']
        event_id = request.form['event_id']
        cursor.execute(
            "INSERT INTO university_event_registrations (student_id,event_id) VALUES (%s,%s)",
            (student_id,event_id)
        )
        db.commit()
        return redirect('/dashboard')
    return render_template('register_event.html')

# Run the app
if __name__ == "__main__":
    app.run(debug=True)