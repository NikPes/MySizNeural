from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger
from sqlalchemy import and_


import models.admission_order_models as ad_order_mod
import logic_models.admission_order_logic as ad_order_log
import logic_models.admission_order_config_logic as conf_order_log
import procedure.exp_admission_order as exp_ad_order


blu_admission_order_config = Blueprint('admission_order_config',
                                       __name__,
                                       template_folder='../templates',
                                       static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/', methods=['GET', 'POST'])
@login_required
def admission_order_config_show():
    menu = build_menu(current_user)
    if current_user.status_user == 'root' or current_user.status_user == 'admin':
        return render_template('admission_order_config.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        order, list_tab_name = conf_order_log.ActionSTDAdmissionOrder.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        order, list_tab_name = conf_order_log.ActionSTDEnumerationWork.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MemberCommissionOrder':
        order, list_tab_name = conf_order_log.ActionMemberCommissionOrder.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name admission_order_config_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        ad_order_mod.STDAdmissionOrder.page = page
        ad_order_mod.STDAdmissionOrder.in_page = in_page
        order, data, count = conf_order_log.ActionSTDAdmissionOrder.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        ad_order_mod.STDEnumerationWork.page = page
        ad_order_mod.STDEnumerationWork.in_page = in_page
        order, data, count = conf_order_log.ActionSTDEnumerationWork.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'MemberCommissionOrder':
        ad_order_mod.MemberCommissionOrder.page = page
        ad_order_mod.MemberCommissionOrder.in_page = in_page
        order, data, count = conf_order_log.ActionMemberCommissionOrder.get_data_list(id_master=get_dat['idMaster'])
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list admission_order_config_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            conf_order_log.ActionSTDAdmissionOrder.get_to_add()
        return jsonify({'title': 'Добавляем стандартный наряд допуск', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            conf_order_log.ActionSTDEnumerationWork.get_to_add()
        return jsonify({'title': 'Определяем комиссию по испытанию средств', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberCommissionOrder':
        if get_dat['idMaster']:
            order, data, list_tab_name, type_field, check_list, def_drop = \
                conf_order_log.ActionMemberCommissionOrder.get_to_add(id_master=get_dat['idMaster'])
            return jsonify({'title': 'Добавляем членов комисии', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': ''})
        else:
            return jsonify({'error': 'Не определена вставка'})

    logger.error('get_info_to_add admission_order_config_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        std_admission_order = ad_order_mod.STDAdmissionOrder(name_order=data['name_order'].strip(),
                                                             id_enumeration_workings=data['id_enumeration_workings'])
        valid = conf_order_log.ActionSTDAdmissionOrder.new_records(std_admission_order)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        std_enumeration_works = ad_order_mod.STDEnumerationWork(name_work=data['name_work'].strip(),
                                                                id_type_order=data['id_type_order'])
        valid = conf_order_log.ActionSTDEnumerationWork.new_records(std_enumeration_works)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionOrder':
        checklist = get_dat['checkList']
        id_master = get_dat['idMaster']
        select = ad_order_mod.MemberCommissionOrder.query.\
            filter(and_(ad_order_mod.MemberCommissionOrder.id_enumeration_work == id_master,
                        ad_order_mod.MemberCommissionOrder.access_status == current_user.access_user)).\
            all()
        for commission in select:
            boo = False
            for key in checklist:
                if commission.id_member == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                ad_order_mod.MemberCommissionOrder.query.filter_by(id=commission.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = ad_order_mod.MemberCommissionOrder(id_enumeration_work=id_master,
                                                           id_member=key,
                                                           access_status=current_user.access_user)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = conf_order_log.ActionMemberCommissionOrder.valid()
        return jsonify({'valid': valid})

    logger.error('new_records admission_order_config_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            conf_order_log.ActionSTDAdmissionOrder.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем стандартнрый наряд', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            conf_order_log.ActionSTDEnumerationWork.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем базовый наряд', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberCommissionOrder':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            conf_order_log.ActionMemberCommissionOrder.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем роль работника согласование/утверждение', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit admission_order_config_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        data = get_dat['dataInput']
        std_admission_order = ad_order_mod.STDAdmissionOrder.query.get(data['idEdit'])
        std_admission_order.name_order = data['name_order'].strip()
        std_admission_order.id_enumeration_workings = data['id_enumeration_workings']
        valid = conf_order_log.ActionSTDAdmissionOrder.edit_record(std_admission_order)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        data = get_dat['dataInput']
        std_enumeration_work = ad_order_mod.STDEnumerationWork.query.get(data['idEdit'])
        std_enumeration_work.name_work = data['name_work'].strip()
        std_enumeration_work.id_type_order = data['id_type_order']
        valid = conf_order_log.ActionSTDEnumerationWork.edit_record(std_enumeration_work)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionOrder':
        data = get_dat['dataInput']
        member_role = ad_order_mod.MemberCommissionOrder.query.get(data['idEdit'])
        member_role.id_role = data['id_role']
        valid = conf_order_log.ActionMemberCommissionOrder.valid(member_role)
        return jsonify({'valid': valid})

    logger.error('edit_record admission_order_config_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        select_std_admission_order = ad_order_mod.STDAdmissionOrder.query.get(get_dat['idDelete'])
        name_of_delete = 'Стандартный наряд: ' + select_std_admission_order.name_order

        return jsonify({'title': 'Вы действительно хотите удалить?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        select_std_admission_order = ad_order_mod.STDEnumerationWork.query.get(get_dat['idDelete'])
        name_of_delete = 'Базовый наряд: ' + select_std_admission_order.name_work

        return jsonify({'title': 'Вы действительно хотите удалить?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record admission_order_config_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order_config.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDAdmissionOrder':
        ad_order_mod.STDAdmissionOrder.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'STDEnumerationWork':
        ad_order_mod.STDEnumerationWork.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record admission_order_config_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})
