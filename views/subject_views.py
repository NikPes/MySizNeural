from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
import models.subject_models as subj_mod
import logic_models.subject_logic as subj_log
import models.working_models as work_mod
from app import db, logger


blu_subject = Blueprint('subject',
                        __name__,
                        template_folder='/templates',
                        static_folder='/static')


# --------------------------------------------------------------------------------------
@blu_subject.route('/', methods=['GET', 'POST'])
@login_required
def subject_show():
    menu = build_menu(current_user)
    for item in menu:
        if item.href == 'subject.subject_show':
            return render_template('subject.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_subject.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Subject':
        order, list_tab_name = subj_log.ActionSubject.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'SubjectDiv':
        order, list_tab_name = subj_log.ActionSubjectDiv.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_subject.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'Subject':
        subj_mod.Subject.page = page
        subj_mod.Subject.in_page = in_page
        order, data, count = subj_log.ActionSubject.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})
    if get_dat['nameTableInBase'] == 'SubjectDiv':
        id_subj = int(get_dat['idMaster'])
        if id_subj:
            subj_mod.SubjectDiv.page = page
            subj_mod.SubjectDiv.in_page = in_page
            order, data, count = subj_log.ActionSubjectDiv.get_data_list(id_subj=id_subj)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    logger.error('get_data_list subject_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_subject.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Subject':
        order, data, list_tab_name, type_field, drop_field, def_drop = subj_log.ActionSubject.get_to_add()
        return jsonify({'title': 'Добавляем объект', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'SubjectDiv':
        if get_dat['idMaster']:
            if subj_mod.Subject.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = subj_mod.Subject.query.filter_by(id=int(get_dat['idMaster'])).first()
            else:
                master = None
            order, data, list_tab_name, type_field, check_list, def_drop = \
                subj_log.ActionSubjectDiv.get_to_add(id_master=get_dat['idMaster'])
            return jsonify({'title': 'Редактируем наличие служб', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': 'в объекте: ' + master.name_subject})
        else:
            return jsonify({'error': 'Не определена вставка'})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_subject.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Subject':
        data = get_dat['dataInput']
        subj = data['name_subject'].strip()
        name_city = data['name_city'].strip()
        if current_user.status_user == 'root':
            access_status = data['access_status']
        else:
            access_status = current_user.access_user
        subject = subj_mod.Subject(name_subject=subj,
                                   name_city=name_city,
                                   access_status=access_status)
        valid = subj_log.ActionSubject.add_subject(subject)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'SubjectDiv':
        id_master = get_dat['idMaster']
        select_subj_div = subj_mod.SubjectDiv.query.filter_by(id_subject=id_master).all()
        checklist = get_dat['checkList']
        for subj_div in select_subj_div:
            boo = False
            for key in checklist:
                if subj_div.id_division == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                subj_mod.SubjectDiv.query.filter_by(id=subj_div.id).delete(synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = subj_mod.SubjectDiv(id_subject=id_master, id_division=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = subj_log.ActionSubjectDiv.add_subj_div()
        return jsonify({'valid': valid})

    logger.error('new_records subject_views error: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_subject.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'Subject':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            subj_log.ActionSubject.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем наименование объукта', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit subject_views error: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_subject.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Subject':
        data = get_dat['dataInput']
        subject = subj_mod.Subject.query.get(data['idEdit'])
        subject.name_subject = data['name_subject'].strip()
        subject.name_city = data['name_city'].strip()
        if current_user.status_user == 'root':
            subject.access_status = data['access_status']
        else:
            subject.access_status = current_user.access_user
        valid = subj_log.ActionSubject.edit_record(subject)
        return jsonify({'valid': valid})

    logger.error('edit_record subject_views error: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_subject.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'Subject':
        select_working = work_mod.Working.query.\
            join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_division == work_mod.Working.id_division).\
            filter(subj_mod.SubjectDiv.id_subject == int(get_dat['idDelete'])).all()
        item_subject = subj_mod.Subject.query.filter_by(id=get_dat['idDelete']).first()
        name_of_delete = item_subject.name_subject
        if select_working:
            for item in select_working:
                field = ({'name': item.fio})
                data.append({'field': field})
            return jsonify({'title': 'Удаление объекта повлияет на:',
                            'name_of_delete': name_of_delete,
                            'data': data,
                            'infoDelete': True})
        return jsonify({'title': 'Вы действительно хотите удалить объект?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record subject_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_subject.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Subject':
        subj_mod.Subject.query.filter_by(id=int(get_dat['idDelete'])). \
            delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record subject_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})
