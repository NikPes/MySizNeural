from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger
import json
from datetime import datetime
from threading import Thread
from config import basedir
import procedure.imp_excel_courses as imp_excel_courses

import models.training_courses_models as train_mod
import logic_models.training_courses_logic as train_log
import models.division_models as div_mod
import models.working_models as work_mod
import procedure.exp_excel_course as exp_excel_course


blu_working_courses = Blueprint('working_courses',
                                __name__,
                                template_folder='../templates',
                                static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/', methods=['GET', 'POST'])
@login_required
def working_courses_show():
    menu = build_menu(current_user)
    return render_template('working_courses.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Division':
        order, list_tab_name = train_log.ActionDivision.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'WorkingTraining':
        order, list_tab_name = train_log.ActionWorkingTraining.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'WorkingCourses':
        order, list_tab_name = train_log.ActionWorkingCourses.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])

    if get_dat['nameTableInBase'] == 'Division':
        div_mod.Division.page = page
        div_mod.Division.in_page = in_page
        order, data, count = train_log.ActionDivision.get_data_list()
        return jsonify({'order': order, 'data': data, 'count': count})
    if get_dat['nameTableInBase'] == 'WorkingTraining':
        work_mod.Working.page = page
        work_mod.Working.in_page = in_page
        order, data, count = train_log.ActionWorkingTraining.get_data_list(id_master=int(get_dat['idMaster']))
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'WorkingCourses':
        train_mod.WorkingCourses.page = page
        train_mod.WorkingCourses.in_page = in_page
        order, data, count = train_log.ActionWorkingCourses.get_data_list(id_master=int(get_dat['idMaster']))
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
            order, data, list_tab_name, type_field, drop_field, def_drop = \
                train_log.ActionTrainingCourses.get_to_add()
            return jsonify({'title': 'Добавляем новый курс', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'CoursesAllPosition':
        if get_dat['idMaster']:
            if train_mod.TrainingCourses.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = train_mod.TrainingCourses.query.filter_by(id=int(get_dat['idMaster'])).first()
            else:
                master = None
            order, data, list_tab_name, type_field, check_list, def_drop = \
                train_log.ActionCoursesAllPosition.get_to_add(id_master=get_dat['idMaster'])
            return jsonify({'title': 'Редактируем список должностей', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': 'относящихся к курсу: ' + master.name_training_courses})
        else:
            return jsonify({'error': 'Не определена вставка'})

    logger.error('get_info_to_add working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        data = get_dat['dataInput']

        train_courses = train_mod.TrainingCourses(name_training_courses=data['name_training_courses'],
                                                  period_training_courses=data['period_training_courses'])
        valid = train_log.ActionTrainingCourses.new_records(train_courses)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'CoursesAllPosition':
        data = get_dat['dataInput']
        id_master = get_dat['idMaster']
        select_course_pos = train_mod.CoursesAllPosition.query.filter_by(id_training_courses=id_master).all()
        checklist = get_dat['checkList']
        for course_pos in select_course_pos:
            boo = False
            for key in checklist:
                if course_pos.id_all_position == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                train_mod.CoursesAllPosition.query.filter_by(id=course_pos.id).delete(synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = train_mod.CoursesAllPosition(id_training_courses=id_master,
                                                     id_all_position=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = train_log.ActionCoursesAllPosition.new_records()
        return jsonify({'valid': valid})

    logger.error('new_records working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            train_log.ActionTrainingCourses.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем курс', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        data = get_dat['dataInput']
        train_courses = train_mod.TrainingCourses.query.get(data['idEdit'])
        train_courses.name_training_courses = data['name_training_courses']
        train_courses.period_training_courses = data['period_training_courses']
        valid = train_log.ActionTrainingCourses.edit_record(train_courses)
        return jsonify({'valid': valid})

    logger.error('edit_record working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        train_courses = train_mod.TrainingCourses.query.filter_by(id=int(get_dat['idDelete'])).first()
        return jsonify({'title': 'Вы действительно хотите удалить курс: ' + train_courses.name_training_courses,
                        'name_of_delete': '',
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        train_mod.TrainingCourses.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record working_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working_courses.route('/action_courses', methods=['GET', 'POST'])
@login_required
def action_courses():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'refreshCourses':
        train_log.ActionWorkingCourses.refresh_courses()
        return jsonify({'valid': True})

    logger.error('action_courses working_courses_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})


@blu_working_courses.route('/export_courses', methods=['GET', 'POST'])
@login_required
def export_courses():
    global myThread
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportCourses':
        myThread = Thread(target=exp_excel_course.export_courses(current_user.access_user))
        myThread.start()
    return jsonify({'action': 'success'})


@blu_working_courses.route('/import_courses', methods=['GET', 'POST'])
@login_required
def import_courses():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    fio = get_dat['column_fio']
    prog = get_dat['column_prog']
    uc = get_dat['column_uc']
    number = get_dat['column_number']
    dates = get_dat['column_date']
    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir+'/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel_courses.imp_courses, args=(place_file,
                                                                      fio,
                                                                      prog,
                                                                      uc,
                                                                      number,
                                                                      dates,
                                                                      current_user.access_user))
        myThread.start()
    return jsonify({'action': 'success'})


@blu_working_courses.route('/progress_bar', methods=['POST'])
def progress_bar():
    global myThread
    if myThread:
        if imp_excel_courses.progress_bar == 100:
            myThread.join()
            return jsonify({'progress': imp_excel_courses.progress_bar, 'action': 'stop'})
        return jsonify({'progress': imp_excel_courses.progress_bar, 'action': ''})

    return jsonify({'action': 'stop'})

