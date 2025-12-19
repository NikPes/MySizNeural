from flask import render_template, redirect, request, url_for, Blueprint
from flask_login import login_user, current_user, login_required, logout_user
from app import db, login, app
from models.user_models import User
import procedure.create_table_db as create_db
from login.login_forms import LoginForm
from logic_models.user_logic import ActionUser

blu_login = Blueprint('login',
                      __name__,
                      template_folder='/templates',
                      static_folder='/static')

@login.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def create_table():
    db.create_all()
    if not User.query.filter_by(login_user='root').first():
        user = User(login_user='root', status_user='root', access_user='all')
        user.pass_user = 'root'
        data = ActionUser.add_user(user)
        return redirect(url_for('login.login'))
    create_db.fill_std_fixtures()
    create_db.fill_stdsize()
    create_db.fill_working_stack()
    create_db.fill_instruction_wpd()
    create_db.fill_programme_learning()
    create_db.fill_division()
    create_db.fill_std_isolate()
    create_db.fill_std_type_order()
    create_db.fill_std_section_measures()
    create_db.fill_std_section_company()


@blu_login.route('/', methods=['GET', 'POST'])
def login():
    if app.config['CREATE_TABLE']:
        create_table()
    form = LoginForm()
    if current_user.is_authenticated:
        user = User.query.filter_by(id=current_user.id).first()
        login_user(user)
        if user.status_user != 'user':
            sheet = 'subject.subject_show'
        else:
            sheet = 'admission_order.admission_order_show'
        return redirect(url_for(sheet))
    if request.method == 'POST':
        user = User.query.filter_by(login_user=form.username.data).first()
        if user is None or not ActionUser.check_password(user, form.password.data):
            return redirect(url_for('login.login'))
        login_user(user)
        if user.status_user != 'user':
            sheet = 'subject.subject_show'
        else:
            sheet = 'admission_order.admission_order_show'
        return redirect(url_for(sheet))
    return render_template('login.html', form=form)


@app.route('/')
def index():
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_login.route('/un_login', methods=['GET', 'POST'])
@login_required
def un_login():
    logout_user()
    return redirect(url_for('login.login'))
