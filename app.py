from flask import Flask, render_template, request, redirect, url_for
from models import db, Bug
import os
from datetime import datetime

app = Flask(__name__)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'bugs.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database with the app
db.init_app(app)

# Create the database tables
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    bugs = Bug.query.all()
    return render_template('index.html', bugs=bugs)

@app.route('/add', methods=['GET', 'POST'])
def add_bug():
    if request.method == 'POST':
        title = request.form.get('title')
        status = request.form.get('status')
        new_bug = Bug(title=title, status=status)
        db.session.add(new_bug)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('bug_form.html', action="Add New")

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_bug(id):
    bug = Bug.query.get_or_404(id)
    if request.method == 'POST':
        bug.title = request.form.get('title')
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('bug_form.html', bug=bug, action="Edit")

@app.route('/update_status/<int:id>', methods=['POST'])
def update_status(id):
    bug = Bug.query.get_or_404(id)
    new_status = request.form.get('status')
    if new_status:
        bug.status = new_status
        if bug.status == 'Done' and not bug.completion_date:
            bug.completion_date = datetime.utcnow()
        elif bug.status != 'Done':
            bug.completion_date = None
        db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>', methods=['POST'])
def delete_bug(id):
    bug = Bug.query.get_or_404(id)
    db.session.delete(bug)
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
