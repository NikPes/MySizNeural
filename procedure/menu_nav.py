from flask import Blueprint
from flask_login import login_required
from collections import namedtuple


blu_menu = Blueprint('menu',
                     __name__,
                     template_folder='../templates',
                     static_folder="../static")


@blu_menu.route('/')
@login_required
def build_menu(user):
    main_menu = []
    menu_name = []
    menu_href = []
    menu_sheet = []
    if user.status_user == 'root':
        menu_name = ('Объекты', 'Работа с СИЗ', 'Работники', 'Инструкции', 'Инвентарь', 'Риски', 'Наряд-допуск',
                     'Наряд-допуск настройка', 'Файлы', 'root')
        menu_href = ('subject.subject_show',
                     'group_siz.group_siz_show',
                     'working.working_show',
                     'instruction.instruction_show',
                     'fixtures.fixtures_show',
                     'risks.risks_show',
                     'admission_order.admission_order_show',
                     'admission_order_config.admission_order_config_show',
                     'link_downloads.downloads_show',
                     'root.root')
        menu_sheet = namedtuple('sheet', 'href name')
    if user.status_user == 'admin':
        menu_name = ('Объекты', 'Работа с СИЗ', 'Работники', 'Курсы обучения', 'Инструкции', 'Инвентарь',
                     'Риски', 'Наряд-допуск', 'Наряд-допуск настройка', 'Файлы')
        menu_href = ('subject.subject_show',
                     'group_siz.group_siz_show',
                     'working.working_show',
                     'training_courses.training_courses_show',
                     'instruction.instruction_show',
                     'fixtures.fixtures_show',
                     'risks.risks_show',
                     'admission_order.admission_order_show',
                     'admission_order_config.admission_order_config_show',
                     'link_downloads.downloads_show')
        menu_sheet = namedtuple('sheet', 'href name')

    if user.status_user == 'user':
        menu_name = ('Наряд-допуск', 'Файлы')
        menu_href = ('admission_order.admission_order_show',
                     'link_downloads.downloads_show')
        menu_sheet = namedtuple('sheet', 'href name')

    i = 0
    for name in menu_name:
        menu_item = menu_sheet(menu_href[i].lower(), name)
        main_menu.append(menu_item)
        i += 1
    return main_menu
