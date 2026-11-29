
from app import app, init_db

# Initialize the SQLite database when Gunicorn starts.
init_db()
