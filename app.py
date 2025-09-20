# File: app.py (Versi Anti Circular Import)

from flask import Flask, redirect, url_for
from db import User # Kita masih butuh User untuk user_loader
import os

# --- PERUBAHAN UTAMA ---
# Impor 'alat' dari file extensions.py
from extensions import db, bcrypt, login_manager

# Import Blueprint
from dashboard.routes import dashboard_bp
from auth.routes import auth_bp

# user_loader sekarang menggunakan login_manager dari extensions
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config["SECRET_KEY"] = "ganti-dengan-secret-key-yang-sangat-aman"
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance', 'local.db')}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    # Inisialisasi 'alat' dengan aplikasi kita
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    
    login_manager.login_view = 'auth.login'

    # Daftarkan Blueprint
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(auth_bp)

    @app.route("/")
    def index():
        return redirect(url_for('dashboard.main_dashboard'))

    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)