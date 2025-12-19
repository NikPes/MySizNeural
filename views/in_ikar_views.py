from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from datetime import datetime
from threading import Thread
import json
from sqlalchemy import and_

from app import db, logger
from config import basedir
import models.in_ikar_models as ikar_mod
import logic_models.in_ikar_logic as ikar_log
import models.working_models as work_mod
import logic_models.working_logic as work_log
import models.group_siz_models as siz_mod
import procedure.imp_excel as imp_excel
import procedure.exp_excel as exp_excel
import procedure.exp_excel_procuring_siz as exp_pro_siz
import procedure.export_word_card as exp_word
import procedure.export_year_siz as year_siz
import procedure.neural_keras as neural_keras

myThread = 0

blu_in_ikar = Blueprint('in_ikar',
                        __name__,
                        template_folder='/templates',
                        static_folder='/static')


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/', methods=['GET', 'POST'])
@login_required
def in_ikar_show():
    menu = build_menu(current_user)
    for item in menu:
        if item.href == 'group_siz.group_siz_show':
            return render_template('ikar.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    pass


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    pass


@blu_in_ikar.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'InIkar':
        order, data, list_tab_name, type_field, drop_field, def_drop = ikar_log.ActionInIkar.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем средство защиты/приспособления', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit in_ikar_views: ', get_dat['nameTableInBase'])
    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'InIkar':
        item_ikar = ikar_mod.InIkar.query.get(data['idEdit'])
        item_ikar.siz_name_ikar = data['siz_name_ikar']
        item_ikar.id_all_siz = data['id_all_siz']
        valid = ikar_log.ActionInIkar.edit_records(item_ikar)
        return jsonify({'valid': valid})

    logger.error('edit_record in_ikar_views: ', get_dat['nameTableInBase'])
    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'InIkar':
        select = ikar_mod.InIkar.query.get(get_dat['idDelete'])
        select_working = work_mod.Working.query.filter_by(personnel_number=select.personnel_number).first()
        name_of_delete = select.siz_name_ikar

        return jsonify({'title': 'Вы действительно хотите удалить у ' + select_working.fio + ' СИЗ?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record in_ikar_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InIkar':
        ikar_mod.InIkar.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record in_ikar_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InIkar':
        id_working = None
        if get_dat['idMaster']:
            id_working = int(get_dat['idMaster'])
        order, list_tab_name = ikar_log.ActionInIkar.get_head_name(id_working=id_working)
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'WorkingIkar':
        order, list_tab_name = ikar_log.ActionWorkingIkar.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'SizInGroup':
        id_working = None
        if get_dat['idMaster']:
            id_working = int(get_dat['idMaster'])
        order, list_tab_name = ikar_log.ActionSizInGroupIkar.get_head_name(id_working=id_working)
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name in_ikar_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'InIkar':
        ikar_mod.InIkar.page = page
        ikar_mod.InIkar.in_page = in_page
        order, data, count = ikar_log.ActionInIkar.get_data_list(id_master=int(get_dat['idMaster']))
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'WorkingIkar':
        work_mod.Working.page = page
        work_mod.Working.in_page = in_page
        order, data, count = ikar_log.ActionWorkingIkar.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})
    if get_dat['nameTableInBase'] == 'SizInGroup':
        working = work_mod.Working.query.filter_by(id=int(get_dat['idMaster'])).first()

        item_gender = work_mod.STDGender.query.filter_by(id=working.id_gender_working).first()
        position_working = work_log.ActionWorking.get_position_working(working, type_position='Основная')

        if position_working.id_group_siz is not None:
            select_name_group_siz = siz_mod.GroupSiz.query.filter_by(id=position_working.id_group_siz).first()
            name_group_siz = select_name_group_siz.name_group_siz
            select_group_siz = siz_mod.GroupSiz.query.\
                filter(and_(siz_mod.GroupSiz.id_gender == item_gender.id,
                            siz_mod.GroupSiz.name_group_siz == name_group_siz)).\
                first()
            siz_mod.SizInGroup.page = page
            siz_mod.SizInGroup.in_page = in_page
            order, data, count = ikar_log.ActionSizInGroupIkar.get_data_list(id_group=select_group_siz.id)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    logger.error('get_data_list in_ikar_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/send_file', methods=['GET', 'POST'])
@login_required
def import_ikar():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    ik_tab = get_dat['ik_tab']
    ik_date = get_dat['ik_date']
    ik_count = get_dat['ik_count']
    ik_name = get_dat['ik_name']
    print(ik_name, ik_count, ik_tab, ik_date)

    if file:
        list_tab_work = work_log.ActionWorking.get_list_tab_work()
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir + '/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.imp_ikar, args=(place_file, list_tab_work,
                                                           ik_tab, ik_date, ik_count, ik_name))
        myThread.start()
    return jsonify({'action': 'success'})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/year_siz_file', methods=['GET', 'POST'])
@login_required
def year_siz_file():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    # size_siz = get_dat['size_siz']
    # year_rab = get_dat['year_rab']
    # one_quarter_rab = get_dat['one_quarter_rab']
    full_provision = get_dat['full_provision']
    year = get_dat['year']

    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir + '/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=year_siz.year_siz_order(year_file=place_file,
                                                         full_provision=full_provision,
                                                         year=year))
        myThread.start()
        return jsonify({'action': 'stop'})
    return jsonify({'action': 'stop'})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/export_excel', methods=['POST'])
@login_required
def export_excel():
    global myThread
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportPresenceSIZ':
        myThread = Thread(target=exp_pro_siz.export_procuring_siz())
        myThread.start()

        myThread = Thread(target=exp_excel.export_presence_siz(current_user))
        myThread.start()
        return jsonify({'action': 'stop'})
    if get_dat['exp_info'] == 'exportOrderSIZ':
        myThread = Thread(target=exp_excel.export_order_siz(current_user, get_dat['date_end']))
        myThread.start()
        return jsonify({'action': 'stop'})
    return jsonify({'action': 'success'})


# --------------------------------------------------------------------------------------
@blu_in_ikar.route('/export_word', methods=['POST'])
@login_required
def export_word():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportCardSIZ':
        exp_word.export_card_siz()
    return jsonify({'action': 'success'})


@blu_in_ikar.route('/progress', methods=['POST'])
def progress():
    global myThread
    if myThread:
        progress_show = 0
        get_dat = request.get_json()
        if get_dat['message'] == 'get_progress_neural':
            progress_show = neural_keras.progress_neural_logic
            if progress_show == 100:
                myThread.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})

        if get_dat['message'] == 'get_progress_excel_exp':
            progress_show = exp_pro_siz.progress_excel
            if progress_show == 100:
                myThread.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})

        # if get_dat['message'] == 'get_progress_excel_exp':
        #     progress_show = exp_excel.progress_excel
        #     if progress_show == 100:
        #         myThread.join()
        #         return jsonify({'progress': int(progress_show), 'action': 'stop'})
        #     return jsonify({'progress': int(progress_show), 'action': ''})

        if get_dat['message'] == 'get_progress_excel_imp':
            progress_show = imp_excel.progress_bar
            if progress_show == 100:
                myThread.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})

        if get_dat['message'] == 'get_progress_year_siz':
            progress_show = year_siz.progress_bar
            if progress_show == 100:
                myThread.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})

        return jsonify({'progress': int(progress_show), 'action': ''})

    return jsonify({'action': 'stop'})
