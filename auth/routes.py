# File: auth/routes.py

from flask import Blueprint, render_template, redirect, url_for, request, flash
from app import db, bcrypt # Import db dan bcrypt dari app.py
from db import User # Import model User
from flask_login import login_user, logout_user, login_required

auth_bp = Blueprint('auth', __name__, template_folder='../templates')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Cek apakah username sudah ada
        user_exists = User.query.filter_by(username=username).first()
        if user_exists:
            flash('Username sudah terdaftar. Silakan gunakan username lain.', 'danger')
            return redirect(url_for('auth.register'))

        # Hash password dan buat user baru
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, password_hash=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registrasi berhasil! Silakan login.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()

        # Cek jika user ada dan password cocok
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user) # Fungsi dari Flask-Login
            return redirect(url_for('dashboard.main_dashboard'))
        else:
            flash('Login gagal. Periksa kembali username dan password.', 'danger')
            return redirect(url_for('auth.login'))

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user() # Fungsi dari Flask-Login
    return redirect(url_for('auth.login'))