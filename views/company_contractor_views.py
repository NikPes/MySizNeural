from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger


import models.company_contractor_models as com_mod
import models.user_models as users
import logic_models.company_contractor_logic as com_log
import logic_models.working_logic as work_log


blu_company_contractor = Blueprint('company_contractor',
                                   __name__,
                                   template_folder='../templates',
                                   static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/', methods=['GET', 'POST'])
@login_required
def company_contractor_show():
    menu = build_menu(current_user)
    for item in menu:
        if item.href == 'admission_order.admission_order_show':
            return render_template('company_contractor.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        order, list_tab_name = com_log.ActionCompanyContractor.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    if get_dat['nameTableInBase'] == 'WorkingCompany':
        order, list_tab_name = com_log.ActionWorkingCompany.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        order, list_tab_name = com_log.ActionAllPositionCompany.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name company_contractor_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        com_mod.CompanyContractor.page = page
        com_mod.CompanyContractor.in_page = in_page
        order, data, count = com_log.ActionCompanyContractor.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    if get_dat['nameTableInBase'] == 'WorkingCompany':
        id_company = int(get_dat['idMaster'])
        if id_company:
            com_mod.WorkingCompany.page = page
            com_mod.WorkingCompany.in_page = in_page
            order, data, count = com_log.ActionWorkingCompany.get_data_list(id_company=id_company)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        com_mod.AllPositionCompany.page = page
        com_mod.AllPositionCompany.in_page = in_page
        order, data, count = com_log.ActionAllPositionCompany.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    logger.error('get_data_list company_contractor_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        order, data, list_tab_name, type_field, drop_field, def_drop = com_log.ActionCompanyContractor.get_to_add()
        return jsonify({'title': 'Добавляем компанию', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'WorkingCompany' and get_dat['idMaster']:
        if com_mod.CompanyContractor.query.get(get_dat['idMaster']):
            master = com_mod.CompanyContractor.query.get(get_dat['idMaster'])
        else:
            master = None
        order, data, list_tab_name, type_field, drop_field, def_drop = com_log.ActionWorkingCompany.\
            get_to_add(id_master=get_dat['idMaster'])
        return jsonify({'title': 'Добавляем работника', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': 'в фирму: ' + master.name_company})

    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        order, data, list_tab_name, type_field, drop_field, def_drop = com_log.ActionAllPositionCompany.get_to_add()
        return jsonify({'title': 'Добавляем должность/профессию', 'data': data,
                        'order': order, 'list_tab_name': list_tab_name, 'type_field': type_field,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add company_contractor_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        data = get_dat['dataInput']
        user_select = users.User.get(data['access_status'])
        company = com_mod.CompanyContractor(name_company=data['name_company'],
                                            store_note=data['store_note'],
                                            access_status=user_select.access_user)
        valid = com_log.ActionCompanyContractor.new_records(company)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'WorkingCompany':
        data = get_dat['dataInput']
        working_contractor = com_mod.WorkingCompany(id_company=data['id_company'],
                                                    fio=data['fio'],
                                                    date_briefing=data['date_briefing'],
                                                    id_position=data['id_position'],
                                                    id_electric=data['id_electric'],
                                                    id_rating=data['id_rating'])
        valid = com_log.ActionWorkingCompany.new_records(working_contractor)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        data = get_dat['dataInput']
        position = com_mod.AllPositionCompany(position=data['position'],
                                              id_meaning_pos=data['id_meaning_pos'])
        valid = com_log.ActionAllPositionCompany.new_records(position)
        return jsonify({'valid': valid})

    logger.error('new_records company_contractor_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        order, data, list_tab_name, type_field, drop_field, def_drop = com_log.ActionCompanyContractor.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем данные компании', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'WorkingCompany':
        order, data, list_tab_name, type_field, drop_field, def_drop = com_log.ActionWorkingCompany.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        order, data, list_tab_name, type_field, drop_field, def_drop = com_log.ActionAllPositionCompany.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit company_contractor_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        company_contractor = com_mod.CompanyContractor.query.get(data['idEdit'])
        company_contractor.name_company = data['name_company']
        company_contractor.store_note = data['store_note']
        if current_user.access_user == 'admin' or current_user.access_user == 'root':
            company_contractor.access_status = data['access_status']
        valid = com_log.ActionCompanyContractor.edit_records(company_contractor)
        return jsonify({'valid': valid})
    if get_dat['nameTableInBase'] == 'WorkingCompany':
        working_company = com_mod.WorkingCompany.query.get(data['idEdit'])
        working_company.id_company = data['id_company']
        working_company.fio = data['fio']
        working_company.dob = data['dob'] if data['dob'] else None
        working_company.date_briefing = data['date_briefing']
        working_company.id_position = data['id_position']
        working_company.id_functional = data['id_functional']
        working_company.id_electric = data['id_electric']
        working_company.id_rating = data['id_rating']
        valid = com_log.ActionWorkingCompany.edit_records(working_company)
        return jsonify({'valid': valid})
    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        position = com_mod.AllPositionCompany.query.get(data['idEdit'])
        position.position = data['position']
        position.id_meaning_pos = data['id_meaning_pos']
        valid = com_log.ActionAllPositionCompany.edit_records(position)
        return jsonify({'valid': valid})

    logger.error('edit_record company_contractor_views: ' + get_dat['nameTableInBase'])
    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        select_company = com_mod.CompanyContractor.query.get(get_dat['idDelete'])
        name_of_delete = select_company.name_company + ' (' + select_company.store_note + ')'

        return jsonify({'title': 'Вы действительно хотите удалить компанию?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})
    if get_dat['nameTableInBase'] == 'WorkingCompany':
        select_working = com_mod.WorkingCompany.query.get(get_dat['idDelete'])
        show_dob = str(select_working.dob) if select_working.dob else '----'
        name_of_delete = select_working.fio + ' (' + show_dob + 'г.р.)'

        return jsonify({'title': 'Вы действительно хотите удалить работника?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        select = com_mod.AllPositionCompany.query.get(get_dat['idDelete'])
        name_of_delete = select.position

        return jsonify({'title': 'Вы действительно хотите удалить должность/профессию?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record company_contractor_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_company_contractor.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'CompanyContractor':
        com_mod.CompanyContractor.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'WorkingCompany':
        com_mod.WorkingCompany.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'AllPositionCompany':
        com_mod.AllPositionCompany.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record company_contractor_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})
