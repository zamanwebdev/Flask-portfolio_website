from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import json
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'portfolio_secret_key_2024'

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data.json')

DEFAULT_DATA = {
    "profile": {
        "name": "Md. Rahim Uddin",
        "title": "Python Flask & Django Web Developer",
        "tagline": "Building powerful web applications with Python",
        "email": "rahim@example.com",
        "phone": "+880 1700-000000",
        "location": "Dhaka, Bangladesh",
        "github": "https://github.com/username",
        "linkedin": "https://linkedin.com/in/username",
        "about": "I am a passionate Python web developer with expertise in Flask and Django frameworks. I love building scalable, efficient web applications and RESTful APIs. With a strong foundation in backend development, I create robust solutions that solve real-world problems."
    },
    "skills": [
        {"name": "Python", "level": 95},
        {"name": "Django", "level": 90},
        {"name": "Flask", "level": 92},
        {"name": "REST API", "level": 88},
        {"name": "PostgreSQL", "level": 80},
        {"name": "MySQL", "level": 82},
        {"name": "HTML/CSS", "level": 75},
        {"name": "JavaScript", "level": 70},
        {"name": "Docker", "level": 65},
        {"name": "Git", "level": 85}
    ],
    "projects": [
        {"id": 1, "title": "E-Commerce Platform", "description": "A full-featured e-commerce platform built with Django, featuring user authentication, product management, cart system, and payment integration.", "tech": ["Django", "PostgreSQL", "Redis", "Stripe"], "github": "https://github.com/username/ecommerce", "live": "https://ecommerce-demo.com"},
        {"id": 2, "title": "REST API Service", "description": "A scalable RESTful API built with Flask for a mobile application, with JWT authentication, rate limiting, and comprehensive documentation.", "tech": ["Flask", "MySQL", "JWT", "Swagger"], "github": "https://github.com/username/api", "live": "https://api-demo.com"},
        {"id": 3, "title": "Task Management System", "description": "A collaborative task management web app with real-time updates using WebSockets, built with Django Channels.", "tech": ["Django", "WebSockets", "Celery", "Redis"], "github": "https://github.com/username/taskmanager", "live": "https://tasks-demo.com"}
    ],
    "experience": [
        {"id": 1, "company": "Tech Solutions Ltd.", "role": "Senior Python Developer", "duration": "2022 - Present", "description": "Led development of multiple Django-based web applications, managed a team of 3 developers, and implemented CI/CD pipelines."},
        {"id": 2, "company": "WebCraft Agency", "role": "Python Backend Developer", "duration": "2020 - 2022", "description": "Developed RESTful APIs using Flask, integrated third-party services, and optimized database queries for performance."}
    ],
    "education": [
        {"id": 1, "degree": "B.Sc. in Computer Science", "institution": "University of Dhaka", "year": "2016 - 2020", "result": "CGPA: 3.75/4.00"}
    ],
    "admin": {"username": "admin", "password": "admin123"}
}

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    save_data(DEFAULT_DATA)
    return DEFAULT_DATA

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

@app.route('/')
def index():
    return render_template('index.html', data=load_data())

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if 'logged_in' in session:
        return redirect(url_for('admin_dashboard'))
    if request.method == 'POST':
        data = load_data()
        if request.form.get('username') == data['admin']['username'] and request.form.get('password') == data['admin']['password']:
            session['logged_in'] = True
            flash('Welcome back!', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Invalid credentials!', 'error')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

@app.route('/admin')
@login_required
def admin_dashboard():
    return render_template('admin_dashboard.html', data=load_data())

@app.route('/admin/profile', methods=['GET', 'POST'])
@login_required
def admin_profile():
    data = load_data()
    if request.method == 'POST':
        for field in ['name','title','tagline','email','phone','location','github','linkedin','about']:
            data['profile'][field] = request.form.get(field, '')
        save_data(data)
        flash('Profile updated! ✅', 'success')
        return redirect(url_for('admin_profile'))
    return render_template('admin_profile.html', data=data)

@app.route('/admin/skills', methods=['GET', 'POST'])
@login_required
def admin_skills():
    data = load_data()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            data['skills'].append({'name': request.form.get('name',''), 'level': int(request.form.get('level',50))})
            flash('Skill added! ✅', 'success')
        elif action == 'delete':
            data['skills'].pop(int(request.form.get('index')))
            flash('Skill deleted!', 'success')
        elif action == 'update':
            idx = int(request.form.get('index'))
            data['skills'][idx] = {'name': request.form.get('name',''), 'level': int(request.form.get('level',50))}
            flash('Skill updated! ✅', 'success')
        save_data(data)
        return redirect(url_for('admin_skills'))
    return render_template('admin_skills.html', data=data)

@app.route('/admin/projects', methods=['GET', 'POST'])
@login_required
def admin_projects():
    data = load_data()
    if request.method == 'POST':
        action = request.form.get('action')
        tech_list = [t.strip() for t in request.form.get('tech','').split(',') if t.strip()]
        if action == 'add':
            new_id = max([p['id'] for p in data['projects']], default=0) + 1
            data['projects'].append({'id': new_id, 'title': request.form.get('title',''), 'description': request.form.get('description',''), 'tech': tech_list, 'github': request.form.get('github',''), 'live': request.form.get('live','')})
            flash('Project added! ✅', 'success')
        elif action == 'delete':
            pid = int(request.form.get('project_id'))
            data['projects'] = [p for p in data['projects'] if p['id'] != pid]
            flash('Project deleted!', 'success')
        elif action == 'update':
            pid = int(request.form.get('project_id'))
            for p in data['projects']:
                if p['id'] == pid:
                    p.update({'title': request.form.get('title',''), 'description': request.form.get('description',''), 'tech': tech_list, 'github': request.form.get('github',''), 'live': request.form.get('live','')})
            flash('Project updated! ✅', 'success')
        save_data(data)
        return redirect(url_for('admin_projects'))
    return render_template('admin_projects.html', data=data)

@app.route('/admin/experience', methods=['GET', 'POST'])
@login_required
def admin_experience():
    data = load_data()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            new_id = max([e['id'] for e in data['experience']], default=0) + 1
            data['experience'].append({'id': new_id, 'company': request.form.get('company',''), 'role': request.form.get('role',''), 'duration': request.form.get('duration',''), 'description': request.form.get('description','')})
            flash('Experience added! ✅', 'success')
        elif action == 'delete':
            eid = int(request.form.get('exp_id'))
            data['experience'] = [e for e in data['experience'] if e['id'] != eid]
            flash('Experience deleted!', 'success')
        elif action == 'update':
            eid = int(request.form.get('exp_id'))
            for e in data['experience']:
                if e['id'] == eid:
                    e.update({'company': request.form.get('company',''), 'role': request.form.get('role',''), 'duration': request.form.get('duration',''), 'description': request.form.get('description','')})
            flash('Experience updated! ✅', 'success')
        save_data(data)
        return redirect(url_for('admin_experience'))
    return render_template('admin_experience.html', data=data)

@app.route('/admin/education', methods=['GET', 'POST'])
@login_required
def admin_education():
    data = load_data()
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            new_id = max([e['id'] for e in data['education']], default=0) + 1
            data['education'].append({'id': new_id, 'degree': request.form.get('degree',''), 'institution': request.form.get('institution',''), 'year': request.form.get('year',''), 'result': request.form.get('result','')})
            flash('Education added! ✅', 'success')
        elif action == 'delete':
            eid = int(request.form.get('edu_id'))
            data['education'] = [e for e in data['education'] if e['id'] != eid]
            flash('Education deleted!', 'success')
        elif action == 'update':
            eid = int(request.form.get('edu_id'))
            for e in data['education']:
                if e['id'] == eid:
                    e.update({'degree': request.form.get('degree',''), 'institution': request.form.get('institution',''), 'year': request.form.get('year',''), 'result': request.form.get('result','')})
            flash('Education updated! ✅', 'success')
        save_data(data)
        return redirect(url_for('admin_education'))
    return render_template('admin_education.html', data=data)

@app.route('/admin/password', methods=['GET', 'POST'])
@login_required
def admin_password():
    if request.method == 'POST':
        data = load_data()
        current = request.form.get('current')
        new_pass = request.form.get('new_password')
        confirm = request.form.get('confirm')
        if current != data['admin']['password']:
            flash('Current password is wrong!', 'error')
        elif new_pass != confirm:
            flash('Passwords do not match!', 'error')
        else:
            data['admin']['password'] = new_pass
            save_data(data)
            flash('Password changed! ✅', 'success')
        return redirect(url_for('admin_password'))
    return render_template('admin_password.html')

app.jinja_env.filters['enumerate'] = enumerate

if __name__ == '__main__':
    app.run(debug=True, port=5000)
