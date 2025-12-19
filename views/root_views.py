from flask import render_template, request, Blueprint, jsonify, redirect, url_for
import json
from flask_login import login_required, current_user
from datetime import datetime
from threading import Thread

import models.user_models as user_mod
from logic_models.user_logic import ActionUser
from procedure.menu_nav import build_menu
from config import basedir
import procedure.imp_excel as imp_excel
import procedure.exp_excel as exp_excel
from app import db


myThread = 0

blu_root = Blueprint('root',
                     __name__,
                     template_folder='../templates',
                     static_folder='../static')


@blu_root.route('/', methods=['GET', 'POST'])
@login_required
def root():
    if current_user.status_user == 'root':
        menu = build_menu(current_user)
        return render_template('root.html', menu=menu)
    return redirect(url_for('login.login'))


@blu_root.route('/export_excel', methods=['GET', 'POST'])
@login_required
def export_excel():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportInfoWorking':
        exp_excel.export_info_working(current_user)
    return jsonify({'action': 'success'})


@blu_root.route('/import_activity', methods=['GET', 'POST'])
@login_required
def import_activity():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    inf_row_begin = get_dat['inf_row_begin']
    inf_point = get_dat['inf_point']
    inf_date = get_dat['inf_date']

    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir+'/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.imp_activity, args=(place_file, inf_row_begin, inf_point, inf_date))
        myThread.start()
    return jsonify({'action': 'success'})


@blu_root.route('/import_tab', methods=['GET', 'POST'])
@login_required
def import_tab():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    inf_tab = get_dat['inf_tab']
    inf_fio = get_dat['inf_fio']

    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir+'/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.imp_tab_ikar, args=(place_file, inf_tab, inf_fio))
        myThread.start()
    return jsonify({'action': 'success'})


@blu_root.route('/import_list_instruction', methods=['GET', 'POST'])
@login_required
def import_list_instruction():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    column_name = get_dat['column_name']
    column_index = get_dat['column_index']
    column_date = get_dat['column_date']
    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir+'/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.imp_list_instruction, args=(place_file,
                                                                       column_name,
                                                                       column_index,
                                                                       column_date))
        myThread.start()
    return jsonify({'action': 'success'})


@blu_root.route('/import_div', methods=['GET', 'POST'])
@login_required
def import_div():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    div = get_dat['column_div']
    pos = get_dat['column_pos']
    fio = get_dat['column_fio']
    tabel = get_dat['column_tabel']
    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir+'/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.imp_division, args=(place_file,
                                                               div,
                                                               pos,
                                                               fio,
                                                               tabel))
        myThread.start()
    return jsonify({'action': 'success'})


@blu_root.route('/import_siz', methods=['GET', 'POST'])
@login_required
def import_siz():
    file = request.files.get('file')
    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir+'/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.imp_siz, args=(place_file,))
        myThread.start()
    return jsonify({'action': 'success'})


@blu_root.route('/progress_root', methods=['POST'])
def progress_root():
    global myThread
    if myThread:
        if imp_excel.progress_bar == 100:
            myThread.join()
            return jsonify({'progress': imp_excel.progress_bar, 'action': 'stop'})
        return jsonify({'progress': imp_excel.progress_bar, 'action': ''})

    return jsonify({'action': 'stop'})


# --------------------------------------------------------------------------------------
@blu_root.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    order, list_tab_name = ActionUser.get_head_name()
    return jsonify({'list_tab_name': list_tab_name, 'order': order})


@blu_root.route('/infoAdd', methods=['POST'])
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'User':
        order, data, list_tab_name, type_field, drop_field, def_drop = ActionUser.get_to_add()
        return jsonify({'title': 'Добавляем пользователя', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})


@blu_root.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'User':
        data = get_dat['dataInput']
        login_user = data['login_user']
        status_user = user_mod.STDStatusUser.query.filter_by(id=int(get_dat['dataInput']['status_user'])).first()
        if current_user.status_user == 'root':
            access_user = data['access_user']
        else:
            access_user = current_user.access_user
        user = user_mod.User(login_user=login_user, status_user=status_user.status_user, access_user=access_user,
                             id_subject=0)
        user.pass_user = data['pass_user']
        valid = ActionUser.add_user(user)
        return jsonify({'valid': valid})
    return jsonify({'error': 'Что то пошло не так :('})


@blu_root.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    user_mod.User.page = page
    user_mod.User.in_page = in_page
    data, order, count = ActionUser.get_data_list()
    return jsonify({'data': data, 'order': order, 'count': count})


@blu_root.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'User':
        data = get_dat['dataInput']
        user = user_mod.User.query.get(data['idEdit'])
        user.login_user = data['login_user']
        user.pass_user = data['pass_user']
        user.access_user = data['access_user']
        user.id_subject = data['id_subject']
        status = user_mod.STDStatusUser.query.filter_by(id=int(get_dat['dataInput']['status_user'])).first()
        user.status_user = status.status_user
        valid = ActionUser.edit_user(user)
        return jsonify({'valid': valid})
    return jsonify({'error': 'Что то пошло не так :('})


@blu_root.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    order, data, list_tab_name, type_field, drop_field, def_drop = ActionUser.get_to_edit(id_edit=id_edit)
    return jsonify({'title': 'Редактируем запись пользователя', 'data': data, 'order': order,
                    'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                    'defDrop': def_drop, 'master': ''})


@blu_root.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'User':
        user_mod.User.query.filter_by(id=int(get_dat['idDelete'])).delete()
        db.session.commit()
    return jsonify({'action': 'success'})


@blu_root.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    user = user_mod.User.query.get(get_dat['idDelete'])
    name_of_delete = user.login_user
    if user.login_user == 'root':
        item = user_mod.User.query.filter_by(login_user='root').count()
        if item < 2:
            return jsonify({'title': 'Нельзя удалить единственного "root" пользователя',
                            'name_of_delete': name_of_delete,
                            'data': data,
                            'infoDelete': True})
    return jsonify({'title': 'Вы действительно хотите удалить пользователя?',
                    'name_of_delete': name_of_delete,
                    'data': data,
                    'infoDelete': False})
