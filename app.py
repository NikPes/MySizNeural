from flask import Flask, Blueprint
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from loguru import logger

from config import Config, basedir

# from flask_migrate import Migrate

app = Flask(__name__)
app.config.from_object(Config)
CORS(app, expose_headers=["Content-Disposition"])

b_crypt = Bcrypt(app)
login = LoginManager(app)
db = SQLAlchemy(app)
logger.add(basedir + '/Logger.log', format='{time} {level} {message}', level='DEBUG', rotation='5 MB')

from procedure.menu_nav import blu_menu
from views.login_views import blu_login
from views.subject_views import blu_subject
from views.division_views import blu_division
from views.working_views import blu_working
from views.group_siz_views import blu_group_siz
from views.in_ikar_views import blu_in_ikar
from views.replace_siz_views import blu_replace_siz
from views.certificate_siz_views import blu_certificate_siz
from views.root_views import blu_root
from views.neural_network_views import blu_neural_network
from views.downloads_views import blu_downloads
from views.isolate_views import blu_isolate
from views.fixtures_views import blu_fixtures
from views.risks_views import blu_risks
from views.instruction_registration_views import blu_instruction_registration
from views.instruction_views import blu_instruction
from views.instruction_theme_views import blu_instruction_theme
from views.programme_views import blu_programme
from views.programme_learning_cfg_view import blu_programme_learning_cfg
from views.admission_order_views import blu_admission_order
from views.admission_order_config_views import blu_admission_order_config
from views.company_contractor_views import blu_company_contractor
from views.manufacture_factory_views import blu_manufacture_factory
from views.training_courses_views import blu_training_courses
from views.working_courses_views import blu_working_courses
from views.examination_working_views import blu_examination_working

app.register_blueprint(blu_menu, url_prefix='/menu')
app.register_blueprint(blu_login, url_prefix='/login')
app.register_blueprint(blu_subject, url_prefix='/subject')
app.register_blueprint(blu_division, url_prefix='/division')
app.register_blueprint(blu_working, url_prefix='/working')
app.register_blueprint(blu_group_siz, url_prefix='/group_siz')
app.register_blueprint(blu_in_ikar, url_prefix='/in_ikar')
app.register_blueprint(blu_replace_siz, url_prefix='/replace_siz')
app.register_blueprint(blu_certificate_siz, url_prefix='/certificate_siz')
app.register_blueprint(blu_root, url_prefix='/root')
app.register_blueprint(blu_neural_network, url_prefix='/neural')
app.register_blueprint(blu_downloads, url_prefix='/link_downloads')
app.register_blueprint(blu_fixtures, url_prefix='/fixtures')
app.register_blueprint(blu_isolate, url_prefix='/isolate')
app.register_blueprint(blu_instruction, url_prefix='/instruction')
app.register_blueprint(blu_instruction_theme, url_prefix='/instruction_theme')
app.register_blueprint(blu_instruction_registration, url_prefix='/instruction_registration')
app.register_blueprint(blu_risks, url_prefix='/risks')
app.register_blueprint(blu_programme, url_prefix='/programme')
app.register_blueprint(blu_programme_learning_cfg, url_prefix='/programme_learning_cfg')
app.register_blueprint(blu_admission_order, url_prefix='/admission_order')
app.register_blueprint(blu_admission_order_config, url_prefix='/admission_order_config')
app.register_blueprint(blu_company_contractor, url_prefix='/company_contractor')
app.register_blueprint(blu_manufacture_factory, url_prefix='/manufacture_factory')
app.register_blueprint(blu_training_courses, url_prefix='/training_courses')
app.register_blueprint(blu_working_courses, url_prefix='/working_courses')
app.register_blueprint(blu_examination_working, url_prefix='/examination_working')

# from working import working_models
# from group_siz import group_siz_models


# pip freeze > requirements.txt
#
#
# Установка всех пакетов по списку производится при выполнении
#
# pip install -r requirements.txt
# 
# 
# Flask-Migrate:
# создадим репозиторий миграции запустив:
# flask db init
# 
# модель в сценарий переноса:
# flask db migrate
# 
# применить изменения в базе данных:
# flask db upgrade
# 
# откат:
# flask db downgrade
#
# indicator-cpufreq
# pip install --upgrade setuptools
# pip install --upgrade pip
# cudahome - user
# cudaworking -password
# distinct()
# deactivate
#
# активация venv
# source .venv/bin/activate
