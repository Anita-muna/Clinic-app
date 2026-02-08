
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Select
from werkzeug.security import generate_password_hash,check_password_hash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

app = Flask(__name__)
login_manager = LoginManager()
login_manager.init_app(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'Anita'
db = SQLAlchemy(app)

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

    med_info = db.relationship('MedInfo', back_populates='user', uselist=False)

    def __repr__(self):
        return f"<User {self.fullname}>"


class MedInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(6), nullable=False)
    phone_no = db.Column(db.Integer, unique = True, nullable = False)
    genotype = db.Column(db.String(2), nullable=False)
    blood_group = db.Column(db.String(3), nullable=False)
    allergies = db.Column(db.String(100), nullable=True)
    med_history = db.Column(db.Text, nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)

    user = db.relationship('User', back_populates='med_info')

    def __repr__(self):
        return f"<MedInfo {self.fullname}>"


with app.app_context():
    db.create_all()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/', methods = ['GET','POST'])
@app.route('/home_page', methods = ['GET', 'POST'])
def home_page():
    return render_template('home_page.html')

@app.route('/signup_page', methods = ['GET', 'POST'])
def signup_page():
    if request.method == 'POST':
        fullname = request.form.get('fullname')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        if password != confirm_password:
            flash('PASSWORDS DO NOT MATCH!', 'danger')
            return redirect(url_for('signup_page'))
        hashed_password = generate_password_hash(password)
        new_user = User(fullname = fullname, email = email, password = hashed_password)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('home_page'))
    return render_template('signup_page.html')

@app.route('/login_page', methods = ['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        check_email = Select(User).where(User.email == email)
        email_true = db.session.execute(check_email).scalar()
        if  email_true and check_password_hash(email_true.password, password):
            login_user(email_true)
            return redirect(url_for('home_page'))
        else:
            flash('INCORRECT PASSWORD OR EMAIL!!!', 'danger')
    return render_template('login_page.html')

@app.route('/med_info_page', methods = ['GET', 'POST'])
@login_required
def med_info_page():
    if request.method == 'POST':
        fullname = request.form.get('fullname')
        age = request.form.get('age')
        gender = request.form.get('gender')
        phone_no = request.form.get('phone_no')
        genotype = request.form.get('genotype')
        blood_group = request.form.get('blood_group')
        allergies = request.form.get('allergies')
        med_history = request.form.get('med_history')
        new_patient = MedInfo(fullname = fullname, age = age, gender = gender, phone_no = phone_no, genotype =genotype,
                              blood_group = blood_group, allergies = allergies, med_history = med_history,
                              user_id = current_user.id)
        db.session.add(new_patient)
        db.session.commit()
        flash('MEDICAL INFORMATION SUBMITTED SUCCESSFULLY! ', 'success')
        return redirect(url_for('home_page'))
    return render_template('med_info_page.html')

@app.route('/gb_page', methods = ['GET', 'POST'])
@login_required
def gb_page():
    if request.method == 'POST':
        search_type = request.form.get('search_type')
        search_value = request.form.get('search_value').upper()
        result = []

        if search_type == 'genotype':
            result = db.session.query(MedInfo).filter(MedInfo.genotype == search_value).all()
            return render_template('result.html', result=result)

        elif search_type == 'blood_group':
            result = db.session.query(MedInfo).filter(MedInfo.blood_group == search_value).all()
            return render_template('result.html', result=result)

    return render_template('gb_page.html')




if __name__ == '__main__':
    app.run(debug = True)

