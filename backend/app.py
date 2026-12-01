from flask_cors import CORS
import os
from pathlib import Path

from flask import Flask
from extensions import db

app = Flask(__name__)
CORS(
    app,
    origins=["http://localhost:5173"],
    supports_credentials=True
)

BASE_DIR = Path(__file__).resolve().parent

app.config["SECRET_KEY"] = os.environ.get(
    "FLASK_SECRET_KEY",
    "dev-only-change-this-secret"
)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"sqlite:///{BASE_DIR / 'trekking.db'}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# Import models before registering routes
import models
from auth import auth_bp
from routes import api_bp
from admin_routes import admin_bp

app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(api_bp, url_prefix="/api")
app.register_blueprint(admin_bp, url_prefix="/api/admin")
from celery_app import make_celery

celery = make_celery(app)
@app.route("/")
def home():
    return {"message": "Trekking Management API is running"}


if __name__ == "__main__":
    app.run(debug=True, port=5001)
