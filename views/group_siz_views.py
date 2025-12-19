from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user

from procedure.menu_nav import build_menu
import models.division_models as div_mod
import models.group_siz_models as siz_mod
import logic_models.group_siz_logic as siz_log
import models.working_models as work_mod
import logic_models.working_logic as work_log
from app import db, logger


blu_group_siz = Blueprint('group_siz',
                          __name__,
                          template_folder='../templates',
                          static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/', methods=['GET', 'POST'])
@login_required
def group_siz_show():
    menu = build_menu(current_user)
    for item in menu:
        if item.href == 'group_siz.group_siz_show':
            return render_template('group_siz.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSiz':
        order, list_tab_name = siz_log.ActionGroupSiz.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'AllSiz':
        order, list_tab_name = siz_log.ActionAllSiz.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'SizInGroup':
        order, list_tab_name = siz_log.ActionSizInGroup.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'GroupSiz':
        siz_mod.GroupSiz.page = page
        siz_mod.GroupSiz.in_page = in_page
        data, order, count = siz_log.ActionGroupSiz.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})
    if get_dat['nameTableInBase'] == 'AllSiz':
        siz_mod.AllSiz.page = page
        siz_mod.AllSiz.in_page = in_page
        data, order, count = siz_log.ActionAllSiz.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})
    if get_dat['nameTableInBase'] == 'SizInGroup':
        id_group = int(get_dat['idMaster'])
        if id_group != -1:
            siz_mod.SizInGroup.page = page
            siz_mod.SizInGroup.in_page = in_page
            data, order, count = siz_log.ActionSizInGroup.get_data_list(id_group=id_group)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    group_siz_to_change = []
    if get_dat['nameTableInBase'] == 'GroupSiz':
        group_siz = siz_mod.GroupSiz.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = '(' + work_log.ActionSTDGender.get_gender(id_item=group_siz.id_gender) + ') ' + \
                         group_siz.name_group_siz
        working_count = work_mod.Working.query.\
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == work_mod.Working.id).\
            join(div_mod.AllPosition, div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position).\
            filter(int(get_dat['idDelete']) == div_mod.AllPosition.id_group_siz).count()
        if 0 < working_count:
            working_select = work_mod.Working.query.\
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == work_mod.Working.id).\
                join(div_mod.AllPosition, div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position).\
                filter(int(get_dat['idDelete']) == div_mod.AllPosition.id_group_siz).all()
            for item in working_select:
                position = work_log.ActionWorking.get_position_working(item, 'Основная')
                field = ({'name': item.fio + ' ' + position.position})
                data.append({'field': field})
            return jsonify({'title': 'Удаление СИЗ повлияет на группу:',
                            'name_of_delete': name_of_delete,
                            'data': data,
                            'infoDelete': True})
        return jsonify({'title': 'Вы действительно хотите удалить группу СИЗ?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})
    if get_dat['nameTableInBase'] == 'AllSiz':
        all_siz_select = siz_mod.AllSiz.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = '(' + work_log.ActionSTDGender.get_gender(id_item=all_siz_select.id_gender_siz) + ') ' + \
                         all_siz_select.siz_name + ' (' + all_siz_select.ott + ')'

        siz_in_group_count = siz_mod.SizInGroup.query.filter_by(id_siz=all_siz_select.id).count()
        if 0 < siz_in_group_count:
            siz_in_group_select = siz_mod.SizInGroup.query.filter_by(id_siz=all_siz_select.id).all()
            for item in siz_in_group_select:
                boo = False
                group_siz = siz_mod.GroupSiz.query.filter_by(id=item.id_group_siz).first()
                for name_group in group_siz_to_change:
                    if group_siz.name_group_siz == name_group['name']:
                        boo = True
                if not boo:
                    group_siz_to_change.append({'name': group_siz.name_group_siz})
            for item in group_siz_to_change:
                field = ({'name': item['name']})
                data.append({'field': field})
            return jsonify({'title': 'Удаление СИЗ повлияет на группу:',
                            'name_of_delete': name_of_delete,
                            'data': data,
                            'infoDelete': True})
        return jsonify({'title': 'Вы действительно хотите удалить СИЗ?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record group_siz_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSiz':
        siz_mod.GroupSiz.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'AllSiz':
        siz_mod.AllSiz.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record group_siz_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'GroupSiz':
        order, data, list_tab_name, type_field, drop_field, def_drop = siz_log.ActionGroupSiz.\
            get_to_edit(id_edit=id_edit)

        return jsonify({'title': 'Редактируем запись группы СИЗ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'AllSiz':
        order, data, list_tab_name, type_field, drop_field, def_drop = siz_log.ActionAllSiz.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем запись СИЗ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'SizInGroup':
        order, data, list_tab_name, type_field, drop_field, def_drop = siz_log.ActionSizInGroup.\
            get_to_edit(id_edit=id_edit)

        return jsonify({'title': 'Редактируем СИЗ в группе', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit group_siz_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то не так :('})


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSiz':
        data = get_dat['dataInput']
        group_siz = siz_mod.GroupSiz.query.get(data['idEdit'])
        group_siz.id_gender = data['id_gender']
        group_siz.name_group_siz = data['name_group_siz'].strip()
        if current_user.status_user == 'root':
            group_siz.access_status = data['access_status']
        else:
            group_siz.access_status = current_user.access_user
        valid = siz_log.ActionGroupSiz.edit_group_siz(group_siz)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'AllSiz':
        data = get_dat['dataInput']
        all_siz = siz_mod.AllSiz.query.get(data['idEdit'])
        all_siz.id_gender_siz = data['id_gender_siz']
        all_siz.siz_name = data['siz_name'].strip()
        all_siz.ott = data['ott'].strip()
        all_siz.price = data['price']
        all_siz.id_type = data['id_type']
        all_siz.id_season = data['id_season']
        all_siz.id_type_size = data['id_type_size']
        all_siz.name_to_order = data['name_to_order'].strip()
        valid = siz_log.ActionAllSiz.edit_all_siz(all_siz)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'SizInGroup':
        data = get_dat['dataInput']
        siz_in_group = siz_mod.SizInGroup.query.get(data['idEdit'])
        siz_in_group.order_get = data['order_get'].strip()
        siz_in_group.paragraph = data['paragraph'].strip()
        siz_in_group.id_siz = data['id_siz']
        siz_in_group.quantity = data['quantity']
        siz_in_group.term = data['term']
        valid = siz_log.ActionSizInGroup.edit_siz_in_group(siz_in_group)
        return jsonify({'valid': valid})

    logger.error('edit_record group_siz_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то не так :('})


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSiz':
        order, data, list_tab_name, type_field, drop_field, def_drop = siz_log.ActionGroupSiz.get_to_add()
        return jsonify({'title': 'Добавляем группу СИЗ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'AllSiz':
        order, data, list_tab_name, type_field, drop_field, def_drop = siz_log.ActionAllSiz.get_to_add()
        return jsonify({'title': 'Добавляем СИЗ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'SizInGroup':
        if get_dat['idMaster']:
            if siz_mod.GroupSiz.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = siz_mod.GroupSiz.query.filter_by(id=int(get_dat['idMaster'])).first()
            else:
                master = None
            order, data, list_tab_name, type_field, check_list, def_drop = \
                siz_log.ActionSizInGroup.get_to_add(id_master=get_dat['idMaster'])
            return jsonify({'title': 'Редактируем наличие СИЗ', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': 'в группе: ' + master.name_group_siz})

    logger.error('get_info_to_add group_siz_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то не так :('})


# --------------------------------------------------------------------------------------
@blu_group_siz.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSiz':
        data = get_dat['dataInput']
        if current_user.status_user == 'root':
            access_status = data['access_status']
        else:
            access_status = current_user.access_user
        group_siz = siz_mod.GroupSiz(id_gender=data['id_gender'],
                                     name_group_siz=data['name_group_siz'].strip(),
                                     access_status=access_status)
        valid = siz_log.ActionGroupSiz.add_group_siz(group_siz)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'AllSiz':
        data = get_dat['dataInput']
        if data['price']:
            price = data['price']
        else:
            price = 0
        all_siz = siz_mod.AllSiz(id_gender_siz=data['id_gender_siz'],
                                 siz_name=data['siz_name'].strip(),
                                 ott=data['ott'].strip(),
                                 price=price,
                                 id_type=data['id_type'],
                                 id_season=data['id_season'],
                                 id_type_size=data['id_type_size'],
                                 name_to_order=data['name_to_order'].strip())
        valid = siz_log.ActionAllSiz.add_all_siz(all_siz)
        return jsonify({'valid': valid})
    if get_dat['nameTableInBase'] == 'SizInGroup':
        checklist = get_dat['checkList']
        id_master = get_dat['idMaster']
        select = siz_mod.SizInGroup.query.filter_by(id_group_siz=id_master).all()
        for siz_in_grup in select:
            boo = False
            for key in checklist:
                if siz_in_grup.id_siz == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                # work_mod.Working.query.filter_by(id_siz_group_working=siz_in_grup.id).\
                #     update({"id_siz_group_working": None}, synchronize_session='evaluate')
                #
                # db.session.commit()
                siz_mod.SizInGroup.query.filter_by(id=siz_in_grup.id).delete(synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = siz_mod.SizInGroup(id_group_siz=id_master,
                                           order_get='None',
                                           paragraph='None',
                                           id_siz=key,
                                           quantity=0,
                                           term=0)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = siz_log.ActionSizInGroup.valid()
        return jsonify({'valid': valid})

    logger.error('new_records group_siz_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})
