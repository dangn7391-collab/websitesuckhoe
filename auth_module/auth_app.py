from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import re

app = Flask(__name__)
app.secret_key = 'auth_secret_key_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─── MODEL ───────────────────────────────────
class User(db.Model):
    __tablename__ = 'users'
    id          = db.Column(db.Integer, primary_key=True)
    username    = db.Column(db.String(80),  unique=True, nullable=False)
    email       = db.Column(db.String(120), unique=True, nullable=False)
    password    = db.Column(db.String(200), nullable=False)
    name        = db.Column(db.String(100), nullable=False)
    age         = db.Column(db.Integer)
    height      = db.Column(db.Float)        # cm
    weight      = db.Column(db.Float)        # kg
    sleep_hours = db.Column(db.Float)        # giờ / đêm
    stressed    = db.Column(db.Boolean, default=False)

with app.app_context():
    db.create_all()

# ─── HELPER ──────────────────────────────────
def validate_register(form):
    errors = []
    if not form.get('name', '').strip():
        errors.append('Họ và tên không được để trống.')
    age = form.get('age')
    if not age or not str(age).isdigit() or not (1 <= int(age) <= 100):
        errors.append('Tuổi phải là số từ 1 đến 100.')
    try:
        h = float(form.get('height', 0))
        if not (50 <= h <= 300):
            raise ValueError
    except (ValueError, TypeError):
        errors.append('Chiều cao phải từ 50 đến 300 cm.')
    try:
        w = float(form.get('weight', 0))
        if not (2 <= w <= 500):
            raise ValueError
    except (ValueError, TypeError):
        errors.append('Cân nặng phải từ 2 đến 500 kg.')
    try:
        s = float(form.get('sleep_hours', 0))
        if not (0 <= s <= 24):
            raise ValueError
    except (ValueError, TypeError):
        errors.append('Số giờ ngủ phải từ 0 đến 24.')
    if not form.get('username', '').strip():
        errors.append('Tên đăng nhập không được để trống.')
    if not re.match(r'^[\w.-]+@[\w.-]+\.\w{2,}$', form.get('email', '')):
        errors.append('Email không hợp lệ.')
    if len(form.get('password', '')) < 6:
        errors.append('Mật khẩu phải có ít nhất 6 ký tự.')
    if form.get('password') != form.get('confirm_password'):
        errors.append('Mật khẩu xác nhận không khớp.')
    return errors

# ─── ROUTES ──────────────────────────────────
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('home'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        if user and check_password_hash(user.password, password):
            session['user_id']   = user.id
            session['user_name'] = user.name
            return redirect(url_for('home'))
        error = 'Tên đăng nhập hoặc mật khẩu không đúng.'
    return render_template('login.html', error=error)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('home'))
    errors = []
    form_data = {}
    if request.method == 'POST':
        form_data = request.form.to_dict()
        errors = validate_register(form_data)
        if not errors:
            if User.query.filter_by(username=form_data['username']).first():
                errors.append('Tên đăng nhập đã tồn tại.')
            elif User.query.filter_by(email=form_data['email']).first():
                errors.append('Email đã được đăng ký.')
        if not errors:
            user = User(
                username    = form_data['username'].strip(),
                email       = form_data['email'].strip().lower(),
                password    = generate_password_hash(form_data['password']),
                name        = form_data['name'].strip(),
                age         = int(form_data['age']),
                height      = float(form_data['height']),
                weight      = float(form_data['weight']),
                sleep_hours = float(form_data['sleep_hours']),
                stressed    = form_data.get('stressed') == 'yes',
            )
            db.session.add(user)
            db.session.commit()
            flash('Đăng ký thành công! Hãy đăng nhập.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html', errors=errors, form=form_data)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    bmi = round(user.weight / ((user.height / 100) ** 2), 1) if user.height else 0
    return render_template('home.html', user=user, bmi=bmi)

if __name__ == '__main__':
    app.run(debug=True, port=5000)