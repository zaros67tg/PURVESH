from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_socketio import SocketIO, send
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123' # Remember to change this to a secure random string in production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
socketio = SocketIO(app)

# ---------------- DATABASE ----------------

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.Text)
    location = db.Column(db.String(200))
    user_id = db.Column(db.Integer)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# -------------- EMERGENCY DATA --------------

emergency_numbers = {
    "India": "112",
    "USA": "911",
    "UK": "999",
    "Canada": "911",
    "Australia": "000"
}

# ---------------- ROUTES ----------------

@app.route('/')
@login_required
def home():
    reports = Report.query.all()
    # Flask will automatically look inside the 'templates' folder for 'index.html'
    return render_template('index.html', emergency_numbers=emergency_numbers, reports=reports)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        hashed = generate_password_hash(request.form['password'])
        user = User(email=request.form['email'], password=hashed)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return '''
    <h2>Register</h2>
    <form method="POST">
    <input name="email" placeholder="Email" required>
    <input name="password" type="password" placeholder="Password" required>
    <button>Register</button>
    </form>
    <a href="/login">Already have an account? Login</a>
    '''

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('home'))
    return '''
    <h2>Login</h2>
    <form method="POST">
    <input name="email" placeholder="Email" required>
    <input name="password" type="password" placeholder="Password" required>
    <button>Login</button>
    </form>
    <a href="/register">Need an account? Register</a>
    '''

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/report', methods=['POST'])
@login_required
def report():
    new_report = Report(
        description=request.form['description'],
        location=request.form['location'],
        user_id=current_user.id
    )
    db.session.add(new_report)
    db.session.commit()
    return redirect(url_for('home'))

@socketio.on('message')
def handleMessage(msg):
    # Broadcasts the message to all connected clients
    send(msg, broadcast=True)

# ---------------- RUN ----------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    # Using socketio.run instead of app.run to support WebSockets
    socketio.run(app, debug=True)