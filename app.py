# app.py - DEBUG VERSION
from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'debug-secret-key-123'
app.debug = True  # Enable detailed error messages

# Database setup


def get_db_connection():
    db_path = os.path.join(os.path.dirname(__file__), 'students.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Drop and recreate table
    cursor.execute('DROP TABLE IF EXISTS students')
    cursor.execute('''
    CREATE TABLE students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        roll TEXT NOT NULL,
        class TEXT NOT NULL,
        gender TEXT NOT NULL,
        subjects TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Add sample data
    sample_data = [
        ('Test Student 1', '1001', 'Class 10', 'Male', 'Math,Science'),
        ('Test Student 2', '1002', 'Class 9', 'Female', 'English,History')
    ]

    for student in sample_data:
        cursor.execute('''
            INSERT INTO students (name, roll, class, gender, subjects)
            VALUES (?, ?, ?, ?, ?)
        ''', student)

    conn.commit()
    conn.close()
    print("✅ Database initialized with sample data")


# Initialize database
init_database()

# Debug middleware to see all requests


@app.before_request
def log_request():
    if request.method == 'POST':
        print(f"\n📨 POST Request to: {request.path}")
        print(f"📦 Form data: {dict(request.form)}")
        print(f"📦 Form files: {dict(request.files)}")

# ========== SIMPLIFIED ROUTES ==========


@app.route('/')
def home():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        # Simple hardcoded login for debugging
        if username == 'admin' and password == 'admin123':
            session['logged_in'] = True
            session['username'] = username
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Use admin/admin123', 'error')

    return '''
    <!DOCTYPE html>
    <html>
    <head><title>Login</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <div class="container mt-5">
            <div class="row justify-content-center">
                <div class="col-md-4">
                    <div class="card p-4">
                        <h2 class="text-center mb-4">Login</h2>
                        <form method="POST">
                            <div class="mb-3">
                                <label>Username</label>
                                <input type="text" name="username" class="form-control" value="admin" required>
                            </div>
                            <div class="mb-3">
                                <label>Password</label>
                                <input type="password" name="password" class="form-control" value="admin123" required>
                            </div>
                            <button type="submit" class="btn btn-primary w-100">Login</button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''


@app.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]
    conn.close()

    return f'''
    <!DOCTYPE html>
    <html>
    <head><title>Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <nav class="navbar navbar-dark bg-primary">
            <div class="container">
                <span class="navbar-brand">MiniSchool ERP</span>
                <a href="/logout" class="btn btn-light">Logout</a>
            </div>
        </nav>
        <div class="container mt-4">
            <h1>Dashboard</h1>
            <p>Welcome, {session.get('username')}!</p>
            <div class="alert alert-info">
                Total Students: <strong>{count}</strong>
            </div>
            <div class="mt-4">
                <a href="/register" class="btn btn-success me-2">➕ Register Student</a>
                <a href="/students" class="btn btn-primary">👥 View Students</a>
            </div>
        </div>
    </body>
    </html>
    '''


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ========== CRITICAL: REGISTRATION FORM ==========


@app.route('/register', methods=['GET', 'POST'])
def register_student():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        print("\n🔍 DEBUG REGISTRATION DATA:")
        print(f"Name: {request.form.get('name')}")
        print(f"Roll: {request.form.get('roll')}")
        print(f"Class: {request.form.get('class')}")
        print(f"Gender: {request.form.get('gender')}")
        print(f"Subjects: {request.form.getlist('subjects')}")

        # Get form data
        name = request.form.get('name', '').strip()
        roll = request.form.get('roll', '').strip()
        class_name = request.form.get('class', '').strip()
        gender = request.form.get('gender', '').strip()
        subjects = request.form.getlist('subjects')

        # Validate
        errors = []
        if not name:
            errors.append("Name is required")
        if not roll:
            errors.append("Roll number is required")
        if not class_name:
            errors.append("Class is required")
        if not gender:
            errors.append("Gender is required")
        if not subjects:
            errors.append("At least one subject is required")

        if errors:
            error_msg = " | ".join(errors)
            print(f"❌ Validation errors: {error_msg}")
            return f'''
            <div class="alert alert-danger">
                <strong>Errors:</strong><br>
                {error_msg}
                <br><br>
                <a href="/register" class="btn btn-warning">Go Back</a>
            </div>
            '''

        # Save to database
        try:
            subjects_str = ', '.join(subjects)
            print(
                f"✅ Saving to DB: {name}, {roll}, {class_name}, {gender}, {subjects_str}")

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO students (name, roll, class, gender, subjects)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, roll, class_name, gender, subjects_str))
            conn.commit()
            student_id = cursor.lastrowid
            conn.close()

            print(f"✅ Success! Student ID: {student_id}")
            return f'''
            <div class="alert alert-success">
                <h4>✅ Student Registered Successfully!</h4>
                <p><strong>Name:</strong> {name}</p>
                <p><strong>Roll No:</strong> {roll}</p>
                <p><strong>Class:</strong> {class_name}</p>
                <p><strong>Student ID:</strong> {student_id}</p>
                <br>
                <a href="/register" class="btn btn-primary">Add Another Student</a>
                <a href="/students" class="btn btn-success">View All Students</a>
            </div>
            '''

        except Exception as e:
            print(f"❌ Database error: {e}")
            return f'''
            <div class="alert alert-danger">
                <h4>❌ Database Error!</h4>
                <p>{str(e)}</p>
                <a href="/register" class="btn btn-warning">Try Again</a>
            </div>
            '''

    # GET request - show form
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Register Student</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
        <style>
            body { background: #f8f9fa; padding: 20px; }
            .card { max-width: 700px; margin: 0 auto; }
            .subject-item { border: 2px solid #dee2e6; border-radius: 8px; padding: 12px; cursor: pointer; margin: 5px; }
            .subject-item:hover { border-color: #0d6efd; background: #f8f9fa; }
            .subject-item.selected { border-color: #0d6efd; background: #e7f1ff; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="card p-4 mt-4">
                <h1 class="text-center mb-4"><i class="fas fa-user-graduate"></i> Register Student</h1>
                
                <form method="POST" action="/register">
                    <!-- Basic Info -->
                    <div class="row mb-3">
                        <div class="col-md-6">
                            <label class="form-label">Full Name *</label>
                            <input type="text" name="name" class="form-control" placeholder="Enter student name" required>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label">Roll Number *</label>
                            <input type="text" name="roll" class="form-control" placeholder="e.g., 101" required>
                        </div>
                    </div>
                    
                    <div class="row mb-3">
                        <div class="col-md-6">
                            <label class="form-label">Class *</label>
                            <select name="class" class="form-select" required>
                                <option value="">Select Class</option>
                                <option>Class 1</option><option>Class 2</option><option>Class 3</option>
                                <option>Class 4</option><option>Class 5</option><option>Class 6</option>
                                <option>Class 7</option><option>Class 8</option><option>Class 9</option>
                                <option>Class 10</option>
                            </select>
                        </div>
                        <div class="col-md-6">
                            <label class="form-label">Gender *</label>
                            <select name="gender" class="form-select" required>
                                <option value="">Select Gender</option>
                                <option>Male</option>
                                <option>Female</option>
                                <option>Other</option>
                            </select>
                        </div>
                    </div>
                    
                    <!-- Subjects -->
                    <div class="mb-4">
                        <label class="form-label">Subjects * (Select at least one)</label>
                        <div class="row" id="subjectsContainer">
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'English')">
                                    <input type="checkbox" name="subjects" value="English" hidden>
                                    <i class="fas fa-book"></i> English
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'Mathematics')">
                                    <input type="checkbox" name="subjects" value="Mathematics" hidden>
                                    <i class="fas fa-calculator"></i> Mathematics
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'Urdu')">
                                    <input type="checkbox" name="subjects" value="Urdu" hidden>
                                    <i class="fas fa-language"></i> Urdu
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'History')">
                                    <input type="checkbox" name="subjects" value="History" hidden>
                                    <i class="fas fa-landmark"></i> History
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'Drawing')">
                                    <input type="checkbox" name="subjects" value="Drawing" hidden>
                                    <i class="fas fa-paint-brush"></i> Drawing
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'Physics')">
                                    <input type="checkbox" name="subjects" value="Physics" hidden>
                                    <i class="fas fa-atom"></i> Physics
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'Biology')">
                                    <input type="checkbox" name="subjects" value="Biology" hidden>
                                    <i class="fas fa-dna"></i> Biology
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'Chemistry')">
                                    <input type="checkbox" name="subjects" value="Chemistry" hidden>
                                    <i class="fas fa-flask"></i> Chemistry
                                </div>
                            </div>
                            <div class="col-md-4 mb-2">
                                <div class="subject-item" onclick="toggleSubject(this, 'Computer Science')">
                                    <input type="checkbox" name="subjects" value="Computer Science" hidden>
                                    <i class="fas fa-laptop-code"></i> Computer Science
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Buttons -->
                    <div class="text-center">
                        <button type="submit" class="btn btn-success btn-lg me-3">
                            <i class="fas fa-check"></i> Submit Registration
                        </button>
                        <a href="/students" class="btn btn-secondary btn-lg">
                            <i class="fas fa-list"></i> View Students
                        </a>
                    </div>
                </form>
            </div>
        </div>
        
        <script>
            function toggleSubject(element, value) {
                const checkbox = element.querySelector('input[type="checkbox"]');
                checkbox.checked = !checkbox.checked;
                element.classList.toggle('selected', checkbox.checked);
            }
            
            // Form validation
            document.querySelector('form').addEventListener('submit', function(e) {
                const selectedSubjects = document.querySelectorAll('input[name="subjects"]:checked');
                if (selectedSubjects.length === 0) {
                    e.preventDefault();
                    alert('⚠️ Please select at least one subject!');
                    return false;
                }
                return true;
            });
        </script>
    </body>
    </html>
    '''


@app.route('/students')
def students_list():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()
    conn.close()

    html = '''
    <!DOCTYPE html>
    <html>
    <head><title>Students</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    </head>
    <body class="bg-light">
        <div class="container mt-4">
            <h1><i class="fas fa-users"></i> Students List</h1>
            <a href="/register" class="btn btn-success mb-3">➕ Add New Student</a>
            <a href="/dashboard" class="btn btn-primary mb-3">📊 Dashboard</a>
    '''

    if students:
        html += '''
        <div class="table-responsive">
            <table class="table table-striped table-hover">
                <thead class="table-dark">
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Roll No</th>
                        <th>Class</th>
                        <th>Gender</th>
                        <th>Subjects</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
        '''

        for student in students:
            html += f'''
            <tr>
                <td>{student['id']}</td>
                <td>{student['name']}</td>
                <td>{student['roll']}</td>
                <td>{student['class']}</td>
                <td>{student['gender']}</td>
                <td>{student['subjects']}</td>
                <td>
                    <a href="/edit/{student['id']}" class="btn btn-sm btn-warning">
                        <i class="fas fa-edit"></i> Edit
                    </a>
                    <a href="/delete/{student['id']}" 
                       class="btn btn-sm btn-danger"
                       onclick="return confirm('Delete {student['name']}?')">
                        <i class="fas fa-trash"></i> Delete
                    </a>
                </td>
            </tr>
            '''

        html += '''
                </tbody>
            </table>
        </div>
        '''
    else:
        html += '''
        <div class="alert alert-info">
            <i class="fas fa-info-circle"></i> No students found. 
            <a href="/register">Register your first student</a>
        </div>
        '''

    html += '''
        </div>
    </body>
    </html>
    '''

    return html


@app.route('/edit/<int:student_id>')
def edit_student(student_id):
    return f"Edit student {student_id} (Not implemented in debug version)"


@app.route('/delete/<int:student_id>')
def delete_student(student_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()

    return redirect('/students')


if __name__ == '__main__':
    print("=" * 60)
    print("🚀 DEBUG MODE: Student Registration Test")
    print("🌐 Server: http://127.0.0.1:5000")
    print("🔑 Login: admin / admin123")
    print("📊 Check terminal for debug messages")
    print("=" * 60)

    app.run(debug=True, port=5000)
