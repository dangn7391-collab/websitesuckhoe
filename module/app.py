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
    height      = db.Column(db.Float)
    weight      = db.Column(db.Float)
    sleep_hours = db.Column(db.Float)
    stressed    = db.Column(db.Boolean, default=False)


class Survey(db.Model):
    __tablename__ = "surveys"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    score = db.Column(db.Integer, nullable=False)

    health = db.Column(
        db.String(50),
        nullable=False
    )

    exercise_score = db.Column(
        db.Integer,
        nullable=False
    )

    water_score = db.Column(
        db.Integer,
        nullable=False
    )

    fastfood_score = db.Column(
        db.Integer,
        nullable=False
    )

    sleep_score = db.Column(
        db.Integer,
        nullable=False
    )

    stress_score = db.Column(
        db.Integer,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

with app.app_context():
    db.create_all()
# ─── HELPER ──────────────────────────────────
def validate_register(form):
    errors = []
    if not form.get('name', '').strip():
        errors.append('Họ và tên không được để trống')
    age = form.get('age')
    if not age or not str(age).isdigit() or not (1 <= int(age) <= 100):
        errors.append('Tuổi phải là số từ 1 đến 100')
    try:
        h = float(form.get('height', 0))
        if not (50 <= h <= 300):
            raise ValueError
    except (ValueError, TypeError):
        errors.append('Chiều cao phải từ 50 đến 300 cm')
    try:
        w = float(form.get('weight', 0))
        if not (2 <= w <= 500):
            raise ValueError
    except (ValueError, TypeError):
        errors.append('Cân nặng phải từ 2 đến 500 kg')
    try:
        s = float(form.get('sleep_hours', 0))
        if not (0 <= s <= 24):
            raise ValueError
    except (ValueError, TypeError):
        errors.append('Số giờ ngủ phải từ 0 đến 24')
    if not form.get('username', '').strip():
        errors.append('Tên đăng nhập không được để trống')
    if not re.match(r'^[\w.-]+@[\w.-]+\.\w{2,}$', form.get('email', '')):
        errors.append('Email không hợp lệ')
    if len(form.get('password', '')) < 6:
        errors.append('Mật khẩu phải có ít nhất 6 ký tự')
    if form.get('password') != form.get('confirm_password'):
        errors.append('Mật khẩu xác nhận không khớp')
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

@app.route('/survey', methods=['GET', 'POST'])
def survey():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        exercise = int(request.form['exercise'])
        water = int(request.form['water'])
        fastfood = int(request.form['fastfood'])
        sleep = int(request.form['sleep'])
        stress = int(request.form['stress'])

        score = (
            exercise +
            water +
            fastfood +
            sleep +
            stress
        )

        advice = []

        if exercise == 0:
            advice.append("Bạn hầu như không vận động. Hãy bắt đầu bằng việc đi bộ 20-30 phút mỗi ngày")
        
        elif exercise == 1:
            advice.append("Bạn đã có vận động nhưng còn ít. Hãy cố gắng tập ít nhất 3-5 buổi mỗi tuần")

        elif exercise == 2:
            advice.append("Mức vận động của bạn khá tốt. Hãy duy trì thói quen này")
        
        else:
            advice.append("Tuyệt vời! Bạn đang vận động rất thường xuyên")

        if water == 0:
            advice.append("Bạn uống quá ít nước. Cơ thể có nguy cơ mất nước và mệt mỏi")

        elif water == 1: 
            advice.append("Bạn nên tăng lượng nước lên khoảng 2 lít mỗi ngày")

        elif water == 2:
            advice.append("Lượng nước của bạn khá hợp lý")   

        else:
            advice.append("Bạn đang duy trì thói quen uống nước rất tốt")    



        if fastfood == 0:
            advice.append("Bạn ăn đồ ăn nhanh quá thường xuyên. Điều này làm tăng nguy cơ béo phì và bệnh tim mạch")

        elif fastfood == 1:
            advice.append("Nên giảm thêm lượng đồ ăn nhanh và tăng rau xanh")

        elif fastfood == 2:
            advice.append("Chế độ ăn của bạn khá ổn")

        else:
            advice.append("Tuyệt vời! Bạn đang hạn chế đồ ăn nhanh rất tốt")

        if sleep == 0:
            advice.append("Bạn ngủ quá ít. Thiếu ngủ kéo dài ảnh hưởng nghiêm trọng tới sức khỏe")

        elif sleep == 1:
            advice.append("Bạn nên cố gắng ngủ đủ 7-8 tiếng mỗi đêm")

        elif sleep == 2:
            advice.append("Giấc ngủ của bạn đang ở mức lý tưởng")

        else:
            advice.append("Bạn ngủ khá nhiều, hãy đảm bảo chất lượng giấc ngủ tốt")

        if stress == 0:
            advice.append("Mức độ căng thẳng của bạn rất cao. Hãy dành thời gian nghỉ ngơi và thư giãn")

        elif stress == 1:
            advice.append("Bạn đang chịu khá nhiều áp lực. Nên cân bằng giữa học tập, công việc và nghỉ ngơi")

        elif stress == 2:
            advice.append("Mức độ căng thẳng của bạn tương đối bình thường")

        else:
            advice.append("Tinh thần của bạn đang khá ổn định")

        if exercise == 0 and sleep == 0:
            advice.append("Thiếu vận động và thiếu ngủ cùng lúc có thể làm giảm sức khỏe nghiêm trọng")

        if fastfood == 0 and water == 0:
            advice.append("Bạn nên cải thiện chế độ ăn uống và tăng lượng nước tiêu thụ hàng ngày")

        health_percent = round((score / 15) * 100)

        if score >= 13:
            health = "Rất tốt"
            color = "success"

            summary = """
            Bạn đang duy trì một lối sống lành mạnh
            Hãy tiếp tục giữ các thói quen tốt hiện tại
            """

        elif score >= 8:
            health = "Khá tốt"
            color = "warning"

            summary = """
            Sức khỏe của bạn ở mức khá
            Một vài thói quen nhỏ cần cải thiện để đạt trạng thái tốt hơn
            """

        else:
            health = "Cần cải thiện"
            color = "danger"

            summary = """
            Có nhiều dấu hiệu cho thấy sức khỏe của bạn đang bị ảnh hưởng bởi thói quen sinh hoạt
            Bạn nên thay đổi dần từng thói quen để cải thiện sức khỏe lâu dài
            """

        survey = Survey(
            user_id=session['user_id'],
            score=score,
            health=health,
            exercise_score=exercise,
            water_score=water,
            fastfood_score=fastfood,
            sleep_score=sleep,
            stress_score=stress
        )

        db.session.add(survey)
        db.session.commit()

        return render_template(
            'result.html',
            score=score,
            health=health,
            color=color,
            health_percent=health_percent,
            advice=advice,
            exercise_score=exercise,
            water_score=water,
            fastfood_score=fastfood,
            sleep_score=sleep,
            stress_score=stress,
            summary=summary,
        )

    return render_template('survey.html')
@app.route('/history')
def history():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    surveys = Survey.query.filter_by(
        user_id=session['user_id']
    ).order_by(
        Survey.created_at.desc()
    ).all()

    return render_template(
    'history.html',
    surveys=surveys
    )
@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
 
    user = db.session.get(User, session['user_id'])
    if user is None:
        session.clear()
        return redirect(url_for('login'))
 
    errors = []
 
    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        age      = request.form.get('age', '')
        height   = request.form.get('height', '')
        weight   = request.form.get('weight', '')
        sleep_hours = request.form.get('sleep_hours', '')
        stressed = request.form.get('stressed') == 'yes'
        email    = request.form.get('email', '').strip().lower()
        new_password       = request.form.get('new_password', '')
        confirm_password   = request.form.get('confirm_password', '')
        current_password   = request.form.get('current_password', '')
 
        # Validate
        if not name:
            errors.append('Họ và tên không được để trống')
        if not age or not str(age).isdigit() or not (1 <= int(age) <= 100):
            errors.append('Tuổi phải là số từ 1 đến 100')
        try:
            h = float(height)
            if not (50 <= h <= 300):
                raise ValueError
        except (ValueError, TypeError):
            errors.append('Chiều cao phải từ 50 đến 300 cm')
        try:
            w = float(weight)
            if not (2 <= w <= 500):
                raise ValueError
        except (ValueError, TypeError):
            errors.append('Cân nặng phải từ 2 đến 500 kg')
        try:
            s = float(sleep_hours)
            if not (0 <= s <= 24):
                raise ValueError
        except (ValueError, TypeError):
            errors.append('Số giờ ngủ phải từ 0 đến 24')
        if not re.match(r'^[\w.-]+@[\w.-]+\.\w{2,}$', email):
            errors.append('Email không hợp lệ')
 
        # Check email uniqueness (exclude current user)
        existing = User.query.filter_by(email=email).first()
        if existing and existing.id != user.id:
            errors.append('Email đã được sử dụng bởi tài khoản khác')
 
        # Password change (optional)
        if new_password:
            if not current_password:
                errors.append('Vui lòng nhập mật khẩu hiện tại để đổi mật khẩu')
            elif not check_password_hash(user.password, current_password):
                errors.append('Mật khẩu hiện tại không đúng')
            elif len(new_password) < 6:
                errors.append('Mật khẩu mới phải có ít nhất 6 ký tự')
            elif new_password != confirm_password:
                errors.append('Mật khẩu xác nhận không khớp')
 
        if not errors:
            user.name        = name
            user.age         = int(age)
            user.height      = float(height)
            user.weight      = float(weight)
            user.sleep_hours = float(sleep_hours)
            user.stressed    = stressed
            user.email       = email
            if new_password:
                user.password = generate_password_hash(new_password)
            db.session.commit()
            session['user_name'] = user.name
            flash('Cập nhật thông tin thành công!', 'success')
            return redirect(url_for('home'))
 
    return render_template('edit_profile.html', user=user, errors=errors)
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
  
@app.route('/home')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # FIX: kiểm tra user tồn tại trước khi truy cập thuộc tính
    user = db.session.get(User, session['user_id'])
    if user is None:
        session.clear()
        flash('Phiên đăng nhập không hợp lệ. Vui lòng đăng nhập lại.', 'danger')
        return redirect(url_for('login'))

    # FIX: kiểm tra cả user lẫn user.height và user.weight
    if user.height and user.weight:
        bmi = round(user.weight / ((user.height / 100) ** 2), 1)
    else:
        bmi = 0

    return render_template('home.html', user=user, bmi=bmi)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
