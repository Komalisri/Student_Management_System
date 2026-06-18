from flask import Flask, render_template, request, redirect, session
import mysql.connector
from flask_mail import Mail, Message

# Create Flask app FIRST
app = Flask(__name__)
app.secret_key = "student123"

# Mail Configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'komalisrirachabattuni@gmail.com'

# Use Gmail App Password, NOT your normal Gmail password
app.config['MAIL_PASSWORD'] = 'yiqm ruhw tcgs zygq'

mail = Mail(app)

# Database Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Komali@2004",
    database="student_db"
)
cursor = db.cursor(buffered=True)

# Home Page
@app.route('/')
def home():
    return render_template('login.html')


# Register
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        cursor = db.cursor(buffered=True)

        cursor.execute("SELECT * FROM admins WHERE email=%s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            return "<h2>Email already registered. Please use another email.</h2>"

        cursor.execute(
            "INSERT INTO admins(username,email,password) VALUES(%s,%s,%s)",
            (username, email, password)
        )

        db.commit()

        return redirect('/login')

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cursor = db.cursor(buffered=True)

        cursor.execute(
            "SELECT * FROM admins WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()

        if user:
            session['admin'] = email
            return redirect('/dashboard')

        return "<h2>Invalid Email or Password</h2>"

    return render_template('login.html')


#Dashboard


@app.route('/dashboard')
def dashboard():

    if 'admin' not in session:
        return redirect('/login')

    cursor = db.cursor(buffered=True)
    cursor.execute("SELECT COUNT(*) FROM students")
    total = cursor.fetchone()[0]

    return render_template(
        'dashboard.html',
        total=total
    )


# Add Student
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():

    if 'admin' not in session:
        return redirect('/login')

    if request.method == 'POST':

        student_name = request.form['student_name']
        roll_number = request.form['roll_number']
        email = request.form['email']
        course = request.form['course']
        phone = request.form['phone']

        cursor = db.cursor(buffered=True)

        cursor.execute(
            """
            INSERT INTO students
            (student_name, roll_number, email, course, phone)
            VALUES(%s,%s,%s,%s,%s)
            """,
            (student_name, roll_number, email, course, phone)
        )

        db.commit()

        return redirect('/view_students')

    return render_template('add_student.html')


# View Students
@app.route('/view_students')
def view_students():

    if 'admin' not in session:
        return redirect('/login')

    search = request.args.get('search', '')

    cur = db.cursor(buffered=True)

    if search:
        cur.execute("""
            SELECT * FROM students
            WHERE student_name LIKE %s
            OR roll_number LIKE %s
            OR email LIKE %s
            OR course LIKE %s
            OR phone LIKE %s
        """, (f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%"))
    else:
        cur.execute("SELECT * FROM students")

    students_list = cur.fetchall()
    cur.close()

    return render_template('view_students.html', students=students_list)

# Edit Student
@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):

    if 'admin' not in session:
        return redirect('/login')

    cursor = db.cursor(buffered=True)

    if request.method == 'POST':

        student_name = request.form['student_name']
        roll_number = request.form['roll_number']
        email = request.form['email']
        course = request.form['course']
        phone = request.form['phone']

        cursor.execute(
            """
            UPDATE students
            SET student_name=%s, roll_number=%s, email=%s, course=%s, phone=%s
            WHERE id=%s
            """,
            (student_name, roll_number, email, course, phone, id)
        )

        db.commit()

        return redirect('/view_students')

    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    student = cursor.fetchone()

    return render_template(
        'edit_student.html',
        student=student
    )

# Delete Student
@app.route('/delete_student/<int:id>')
def delete_student(id):

    if 'admin' not in session:
        return redirect('/login')

    cursor = db.cursor(buffered=True)

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect('/view_students')


# Logout
@app.route('/logout')
def logout():

    session.pop('admin', None)

    return redirect('/login')
# about




#forgot password
@app.route('/forgot_password')
def forgot_password():
    return render_template('forgot_password.html')


@app.route('/reset_password/<email>', methods=['GET', 'POST'])
def reset_password(email):

    if request.method == 'POST':

        new_password = request.form['password']

        cursor = db.cursor(buffered=True)
        cursor.execute(
            "UPDATE admins SET password=%s WHERE email=%s",
            (new_password, email)
        )

        db.commit()

        return redirect('/login')

    return render_template(
        'reset_password.html',
        email=email
    )





    
@app.route('/send_reset_link', methods=['POST'])
def send_reset_link():

    email = request.form['email']

    cursor = db.cursor(buffered=True)

    cursor.execute(
        "SELECT * FROM admins WHERE email=%s",
        (email,)
    )

    user = cursor.fetchone()

    if user:

        reset_link = f"http://127.0.0.1:5000/reset_password/{email}"

        msg = Message(
            "Password Reset Request",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email]
        )

        msg.body = f"""
Hello,

Click the link below to reset your password:

{reset_link}

If you did not request this, ignore this email.
"""

        mail.send(msg)

        return "<h2>Reset link sent to your email.</h2>"

    return "<h2>Email not found.</h2>"




if __name__ == "__main__":
    app.run(debug=True)
