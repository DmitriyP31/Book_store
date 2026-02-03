from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.schemas import (UserRegistrationSchema, UserLoginSchema, VerificationCodeSchema, 
                         validate_form_data, 
                         format_validation_errors
                        )
import random

bp = Blueprint('auth', __name__, url_prefix='/auth')


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        validated, errors = validate_form_data(UserRegistrationSchema, request.form.to_dict())
        
        if errors:
            error_message = format_validation_errors(errors)
            flash(error_message, 'danger')
            return render_template('auth/register.html')
        
        try:
            validated.validate_passwords_match()
        except ValueError as e:
            flash(str(e), 'danger')
            return render_template('auth/register.html')
        
        if User.query.filter_by(email=validated.email).first():
            flash('Пользователь с таким email уже существует', 'danger')
            return render_template('auth/register.html')
        
        verification_code = str(random.randint(1000, 9999))
        session['verification_code'] = verification_code
        session['user_data'] = {
            'first_name': validated.first_name,
            'last_name': validated.last_name,
            'email': validated.email,
            'phone': validated.phone,
            'password': validated.password
        }
        
        flash(f'Код подтверждения (для теста): {verification_code}', 'info')
        return redirect(url_for('auth.verify'))
    
    return render_template('auth/register.html')


@bp.route('/verify', methods=['GET', 'POST'])
def verify():
    if 'verification_code' not in session:
        flash('Сначала заполните форму регистрации', 'warning')
        return redirect(url_for('auth.register'))
    
    if request.method == 'POST':
        validated, errors = validate_form_data(VerificationCodeSchema, request.form.to_dict())
        
        if errors:
            error_message = format_validation_errors(errors)
            flash(error_message, 'danger')
            return render_template('auth/verify.html')
        
        if validated.code == session.get('verification_code'):
            user_data = session.get('user_data')
            
            user = User(
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                email=user_data['email'],
                phone=user_data['phone'],
                is_verified=True
            )
            user.set_password(user_data['password'])
            
            db.session.add(user)
            db.session.commit()
            
            session.pop('verification_code', None)
            session.pop('user_data', None)
            
            flash('Регистрация успешно завершена! Теперь вы можете войти.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Неверный код подтверждения', 'danger')
    
    return render_template('auth/verify.html')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        validated, errors = validate_form_data(UserLoginSchema, request.form.to_dict())
        
        if errors:
            error_message = format_validation_errors(errors)
            flash(error_message, 'danger')
            return render_template('auth/login.html')
        
        user = User.query.filter_by(email=validated.email).first()
        
        if user and user.check_password(validated.password):
            login_user(user, remember=validated.remember)
            next_page = request.args.get('next')
            flash(f'Добро пожаловать, {user.first_name}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('main.index'))
        else:
            flash('Неверный email или пароль', 'danger')
    
    return render_template('auth/login.html')


@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы успешно вышли из системы', 'info')
    return redirect(url_for('main.index'))


@bp.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html')
