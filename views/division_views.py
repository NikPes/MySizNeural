from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
import models.division_models as div_mod
import logic_models.division_logic as div_log
import models.working_models as work_mod
from app import db, logger


blu_division = Blueprint('division',
                         __name__,
                         template_folder='/templates',
                         static_folder='/static')


# --------------------------------------------------------------------------------------
@blu_division.route('/', methods=['GET', 'POST'])
@login_required
def division_show():
    menu = build_menu(current_user)
    return render_template('division.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_division.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Division':
        order, list_tab_name = div_log.ActionDivision.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'AllPosition':
        order, list_tab_name = div_log.ActionAllPosition.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'DivPosition':
        id_div = None
        if get_dat['idMaster']:
            id_div = int(get_dat['idMaster'])
        order, list_tab_name = div_log.ActionDivPosition.get_head_name(id_div=id_div)
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('wrong received nameTableInBase: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_division.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'Division':
        div_mod.Division.page = page
        div_mod.Division.in_page = in_page
        order, data, count = div_log.ActionDivision.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})
    if get_dat['nameTableInBase'] == 'AllPosition':
        div_mod.AllPosition.page = page
        div_mod.AllPosition.in_page = in_page
        order, data, count = div_log.ActionAllPosition.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})
    if get_dat['nameTableInBase'] == 'DivPosition':
        id_div = int(get_dat['idMaster'])
        if id_div:
            div_mod.DivPosition.page = page
            div_mod.DivPosition.in_page = in_page
            order, data, count = div_log.ActionDivPosition.get_data_list(id_div=id_div)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    logger.error('wrong received nameTableInBase: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_division.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Division':
        order, data, list_tab_name, type_field, drop_field, def_drop = div_log.ActionDivision.get_to_add()
        return jsonify({'title': 'Добавляем службу', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'AllPosition':
        order, data, list_tab_name, type_field, drop_field, def_drop = div_log.ActionAllPosition.get_to_add()
        return jsonify({'title': 'Добавляем должность', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'DivPosition':
        if get_dat['idMaster']:
            if div_mod.Division.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = div_mod.Division.query.filter_by(id=int(get_dat['idMaster'])).first()
            else:
                master = None
            order, data, list_tab_name, type_field, check_list, def_drop = \
                div_log.ActionDivPosition.get_to_add(id_master=int(get_dat['idMaster']))
            return jsonify({'title': 'Редактируем наличие должностей', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': 'в службе: ' + master.division})

    logger.error('wrong received nameTableInBase: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_division.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Division':
        data = get_dat['dataInput']
        if current_user.status_user == 'root':
            access_status = data['access_status']
        else:
            access_status = current_user.access_user
        division = div_mod.Division(division=data['division'].strip(),
                                    access_status=access_status)
        valid = div_log.ActionDivision.new_records(division)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'AllPosition':
        data = get_dat['dataInput']
        if current_user.status_user == 'root':
            access_status = current_user.access_user
        else:
            access_status = current_user.access_user
        all_position = div_mod.AllPosition(position=data['position'].strip(),
                                           id_meaning_pos=data['id_meaning_pos'],
                                           id_position_type=data['id_position_type'],
                                           id_group_siz=data['id_group_siz'] if data['id_group_siz'] != 'None' else None,
                                           access_status=access_status)
        valid = div_log.ActionAllPosition.new_records(all_position)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'DivPosition':
        id_master = get_dat['idMaster']
        checklist = get_dat['checkList']
        select_div = div_mod.DivPosition.query.filter_by(id_division=id_master).all()
        for item_div in select_div:
            boo = False
            for key in checklist:
                if item_div.id_position == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                work_mod.Working.query.filter_by(id_division=item_div.id).update({"id_division": None},
                                                                                 synchronize_session='evaluate')
                db.session.commit()
                div_mod.DivPosition.query.filter_by(id=item_div.id).delete(synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = div_mod.DivPosition(id_division=id_master, id_position=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = div_log.ActionDivPosition.new_records()
        return jsonify({'valid': valid})

    logger.error('new_records division_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_division.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'Division':
        order, data, list_tab_name, type_field, drop_field, def_drop = div_log.ActionDivision.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем запись службы', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'AllPosition':
        order, data, list_tab_name, type_field, drop_field, def_drop = div_log.ActionAllPosition.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем должность', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'DivPosition':
        order, data, list_tab_name, type_field, drop_field, def_drop = div_log.ActionDivPosition.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем состав должностей в службе', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit division_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_division.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'Division':
        select_working = work_mod.Working.query.filter_by(id_division=get_dat['idDelete']).all()
        item_div = div_mod.Division.query.filter_by(id=get_dat['idDelete']).first()
        name_of_delete = item_div.division
        if select_working:
            for item in select_working:
                field = ({'name': item.fio})
                data.append({'field': field})
            return jsonify({'title': 'Удаление службы повлияет на:',
                            'name_of_delete': name_of_delete,
                            'data': data,
                            'infoDelete': True})
        return jsonify({'title': 'Вы действительно хотите удалить службу?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'AllPosition':
        all_pos_select = div_mod.AllPosition.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = all_pos_select.position
        select_working = work_mod.Working.query. \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == int(get_dat['idDelete'])). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()
        if select_working:
            for item in select_working:
                field = ({'name': item.fio})
                data.append({'field': field})
            return jsonify({'title': 'Удаление должности повлияет на:',
                            'name_of_delete': name_of_delete,
                            'data': data,
                            'infoDelete': True})
        return jsonify({'title': 'Вы действительно хотите удалить должность?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record division_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_division.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'DivPosition':
        work_mod.Working.query.filter_by(id_division=int(get_dat['idDelete'])). \
            update({"id_division_working": None}, synchronize_session='evaluate')
        div_mod.DivPosition.query.filter_by(id=int(get_dat['idDelete'])). \
            delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'Division':
        div_mod.DivPosition.query.filter_by(id_division=int(get_dat['idDelete'])). \
            delete(synchronize_session='evaluate')
        div_mod.Division.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'AllPosition':
        div_mod.AllPosition.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record division_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_division.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()

    if get_dat['nameTableInBase'] == 'Division':
        data = get_dat['dataInput']
        division = div_mod.Division.query.get(data['idEdit'])
        division.division = data['division'].strip()
        division.warehouse_number = data['warehouse_number'].strip()
        if current_user.status_user == 'root':
            division.access_status = data['access_status']
        else:
            division.access_status = current_user.access_user
        valid = div_log.ActionDivision.edit_records(division)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'AllPosition':
        data = get_dat['dataInput']
        all_position = div_mod.AllPosition.query.get(data['idEdit'])
        all_position.position = data['position'].strip()
        all_position.id_meaning_pos = data['id_meaning_pos']
        all_position.id_position_type = data['id_position_type']
        all_position.id_group_siz = data['id_group_siz'] if data['id_group_siz'] != 'None' else None
        if current_user.status_user == 'root':
            all_position.access_status = data['access_status']
        else:
            all_position.access_status = current_user.access_user
        valid = div_log.ActionAllPosition.edit_records(all_position)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'DivPosition':
        select = div_mod.AllPosition.query.all()
        for item in select:
            item.access_status = 'roo'
            db.session.add(item)
        db.session.commint()

        data = get_dat['dataInput']
        pos_in_div = div_mod.DivPosition.query.get(data['idEdit'])
        pos_in_div.id_position = data['id_position']
        valid = div_log.ActionDivPosition.edit_records(pos_in_div)
        return jsonify({'valid': valid})

    logger.error('edit_record division_views: ', get_dat['nameTableInBase'])
    return jsonify({'action': 'error'})
