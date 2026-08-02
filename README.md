# PURVESH - Women Safety App

A Flask-based women safety web application with user accounts, safety incident reporting, emergency contact numbers, and real-time chat.

## Features

* User registration and login (password hashing via `werkzeug.security`)
* Report safety incidents with description and location
* Emergency numbers for India (112), USA (911), UK (999), Canada (911), and Australia (000)
* Real-time chat via Flask-SocketIO

## Setup

```bash
cd women_safety_app
pip install flask flask-sqlalchemy flask-login flask-socketio
python app.py
```

The application creates the SQLite database automatically on first run and serves on `http://127.0.0.1:5000`.

## Notes

* Change the hardcoded `SECRET_KEY` in `app.py` to a secure random string before deploying.