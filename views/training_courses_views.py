from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger

import models.training_courses_models as train_mod
import logic_models.training_courses_logic as train_log


blu_training_courses = Blueprint('training_courses',
                                 __name__,
                                 template_folder='../templates',
                                 static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/', methods=['GET', 'POST'])
@login_required
def training_courses_show():
    menu = build_menu(current_user)
    return render_template('training_courses.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        order, list_tab_name = train_log.ActionTrainingCourses.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'CoursesAllPosition':
        order, list_tab_name = train_log.ActionCoursesAllPosition.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        order, list_tab_name = train_log.ActionKeyTrainingCourses.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        train_mod.TrainingCourses.page = page
        train_mod.TrainingCourses.in_page = in_page
        order, data, count = train_log.ActionTrainingCourses.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'CoursesAllPosition':
        id_courses = int(get_dat['idMaster'])
        if id_courses:
            train_mod.CoursesAllPosition.page = page
            train_mod.CoursesAllPosition.in_page = in_page
            order, data, count = train_log.ActionCoursesAllPosition.get_data_list(id_training_courses=id_courses)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})
    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        train_mod.KeyTrainingCourses.page = page
        train_mod.KeyTrainingCourses.in_page = in_page
        order, data, count = train_log.ActionKeyTrainingCourses.get_data_list(id_master=int(get_dat['idMaster']))
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/infoAdd', methods=['POST'])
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

    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        if get_dat['idMaster']:
            if train_mod.TrainingCourses.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = train_mod.TrainingCourses.query.filter_by(id=int(get_dat['idMaster'])).first()
            else:
                master = None
            order, data, list_tab_name, type_field, drop_field, def_drop = \
                train_log.ActionKeyTrainingCourses.get_to_add()
            return jsonify({'title': 'Добавляем ключевое слово', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': 'для курса: ' + master.name_training_courses})

        else:
            return jsonify({'error': 'Не определена вставка'})

    logger.error('get_info_to_add training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        data = get_dat['dataInput']

        train_courses = train_mod.TrainingCourses(name_training_courses=data['name_training_courses'],
                                                  period_training_courses=data['period_training_courses'],
                                                  justification_courses=data['justification_courses'])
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

    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        data = get_dat['dataInput']
        key_word = data['key_training_courses'].strip()
        input_key_word = train_mod.KeyTrainingCourses(key_training_courses=key_word,
                                                      id_training_courses=int(get_dat['idMaster']))
        valid = train_log.ActionKeyTrainingCourses.add_input_key_word(input_key_word, id_master=int(get_dat['idMaster']))
        return jsonify({'valid': valid})

    logger.error('new_records training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/getToEdit', methods=['POST'])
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

    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        order, data, list_tab_name, type_field, drop_field, def_drop = train_log.ActionKeyTrainingCourses.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем ключ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        data = get_dat['dataInput']
        train_courses = train_mod.TrainingCourses.query.get(data['idEdit'])
        train_courses.name_training_courses = data['name_training_courses']
        train_courses.period_training_courses = data['period_training_courses']
        train_courses.justification_courses = data['justification_courses']
        valid = train_log.ActionTrainingCourses.edit_record(train_courses)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        data = get_dat['dataInput']
        key_word = train_mod.KeyTrainingCourses.query.get(data['idEdit'])
        key_word.key_training_courses = data['key_training_courses'].strip()
        valid = train_log.ActionKeyTrainingCourses.edit_key_word(key_word)
        return jsonify({'valid': valid})

    logger.error('edit_record training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/delete', methods=['POST'])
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

    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        neural_select = train_mod.KeyTrainingCourses.query.get(get_dat['idDelete'])
        name_of_delete = neural_select.key_training_courses

        return jsonify({'title': 'Вы действительно хотите удалить ключевое слово?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_training_courses.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'TrainingCourses':
        train_mod.TrainingCourses.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    if get_dat['nameTableInBase'] == 'KeyTrainingCourses':
        train_mod.KeyTrainingCourses.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record training_courses_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})
