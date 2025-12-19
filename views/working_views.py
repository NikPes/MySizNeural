from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from sqlalchemy import and_
from threading import Thread

import procedure.menu_nav as nav_menu
import models.working_models as work_mod
import models.division_models as div_mod
import logic_models.working_logic as work_log
import procedure.exp_exam_working as exp_exam
import procedure.export_list_working as exp_list

from app import db, logger

myThread = 0

blu_working = Blueprint('working',
                        __name__,
                        template_folder='../templates',
                        static_folder="../static")


# --------------------------------------------------------------------------------------
@blu_working.route('/', methods=['GET', 'POST'])
@login_required
def working_show():
    menu = nav_menu.build_menu(current_user)
    return render_template('working.html',
                           menu=menu)


# --------------------------------------------------------------------------------------
@blu_working.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Working':
        order, list_tab_name = work_log.ActionWorking.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'WorkingPosition':
        id_working = None
        if get_dat['idMaster']:
            id_working = int(get_dat['idMaster'])
        order, list_tab_name = work_log.ActionWorkingPosition.get_head_name(id_working=id_working)
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MemberCommissionExamGraphics':
        order, list_tab_name = work_log.ActionMemberCommissionExamGraphics.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'Working':
        work_mod.Working.page = page
        work_mod.Working.in_page = in_page
        order, data, count = work_log.ActionWorking.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    if get_dat['nameTableInBase'] == 'WorkingPosition':
        if get_dat['idMaster']:
            id_working = int(get_dat['idMaster'])
            if id_working != -1:
                work_mod.WorkingPosition.page = page
                work_mod.WorkingPosition.in_page = in_page
                order, data, count = work_log.ActionWorkingPosition.get_data_list(
                    id_working=id_working)
                return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
            else:
                return jsonify({'show': 'true'})
        else:
            return jsonify({'show': 'false'})
    if get_dat['nameTableInBase'] == 'MemberCommissionExamGraphics':
        work_mod.MemberCommissionExamGraphics.page = page
        work_mod.MemberCommissionExamGraphics.in_page = in_page
        order, data, count = work_log.ActionMemberCommissionExamGraphics.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    return jsonify({'error': 'Что то пошло не так :('})


@blu_working.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Working':
        order, data, list_tab_name, type_field, drop_field, def_drop = work_log.ActionWorking.get_to_add()
        return jsonify({'title': 'Добавляем работника', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'WorkingPosition':
        if get_dat['idMaster']:
            master = work_mod.Working.query.filter_by(id=int(get_dat['idMaster'])).first()
            show_master = master.fio
            order, data, list_tab_name, type_field, check_list, def_drop = \
                work_log.ActionWorkingPosition.get_to_add(id_master=get_dat['idMaster'])
            return jsonify({'title': 'Редактируем наличие смежных профессий:', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': show_master})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'MemberCommissionExamGraphics':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            work_log.ActionMemberCommissionExamGraphics.get_to_add()
        return jsonify({'title': 'Добавляем согласованта/утверждающего', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add working_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


@blu_working.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'Working':
        working = work_mod.Working(fio=data['fio'].strip(),
                                   id_division=int(data['id_division']),
                                   id_electric=data['id_electric'],
                                   id_rating=data['id_rating'],
                                   personnel_number=data['personnel_number'].strip(),
                                   id_financially_responsible_division=data['id_financially_responsible_division']
                                   if data['id_financially_responsible_division'] != 'null' else None,
                                   date_begin=data['date_begin'] if data['date_begin'] != '' else None,
                                   date_change=data['date_change'] if data['date_change'] != '' else None,
                                   id_gender_working=data['id_gender_working'],
                                   id_winter_clothes=data['id_winter_clothes'],
                                   id_summer_clothes=data['id_summer_clothes'],
                                   id_winter_footwear=data['id_winter_footwear'],
                                   id_summer_footwear=data['id_summer_footwear'],
                                   id_head_size=data['id_head_size'],
                                   id_gas_mask_size=data['id_gas_mask_size'],
                                   id_mask_size=data['id_mask_size'],
                                   id_mittens=data['id_mittens'],
                                   id_gloves=data['id_gloves'])
        valid = work_log.ActionWorking.add_working(working)
        work_log.ActionWorking.main_position_add(working, data['id_position'])
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'WorkingPosition':
        checklist = get_dat['checkList']
        id_master = get_dat['idMaster']
        select_type_pos = div_mod.STDPosType.query.filter_by(pos_type='Совмещение').first()
        combine_position_working = work_mod.WorkingPosition.query.\
            join(div_mod.AllPosition, div_mod.AllPosition.id_position_type == select_type_pos.id).\
            filter(div_mod.AllPosition.access_status == current_user.access_user).\
            filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                        work_mod.WorkingPosition.id_working == int(id_master))).all()
        for item in combine_position_working:
            boo = False
            for key in checklist:
                if item.id_all_position == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                work_mod.WorkingPosition.query.filter_by(id=item.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = work_mod.WorkingPosition(id_working=id_master,
                                                 id_all_position=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = work_log.ActionWorkingPosition.valid()
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionExamGraphics':
        data = get_dat['dataInput']
        list_member = work_mod.MemberCommissionExamGraphics(id_working=data['id_working'],
                                                            id_std_role=data['id_std_role'],
                                                            access_status=current_user.access_user)
        valid = work_log.ActionMemberCommissionExamGraphics.new_records(list_member)
        return jsonify({'valid': valid})

    logger.error('new_records working_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'Working':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            work_log.ActionWorking.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем запись работника', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'WorkingPosition':
        order, data, list_tab_name, type_field, drop_field, def_drop, name_pos = \
            work_log.ActionWorkingPosition.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем дату экзамена: ' + name_pos, 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberCommissionExamGraphics':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            work_log.ActionMemberCommissionExamGraphics.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем комиссию соглосования графиков экзаменов', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'Working':
        working = work_mod.Working.query.get(data['idEdit'])
        work_log.ActionWorking.main_position_add(working, data['id_position'])

        working.fio = data['fio'].strip()
        working.id_division = int(data['id_division'])
        working.id_electric = data['id_electric']
        working.id_rating = data['id_rating']
        working.personnel_number = data['personnel_number'].strip()
        if data['id_financially_responsible_division'] == 'null':
            working.id_financially_responsible_division = None
        else:
            working.id_financially_responsible_division = data['id_financially_responsible_division']
        working.id_gender_working = data['id_gender_working']
        if data['date_begin'] != '':
            working.date_begin = data['date_begin']
        else:
            working.date_begin = None
        if data['date_change'] != '':
            working.date_change = data['date_change']
        else:
            working.date_change = None
        working.id_winter_clothes = data['id_winter_clothes']
        working.id_summer_clothes = data['id_summer_clothes']
        working.id_winter_footwear = data['id_winter_footwear']
        working.id_summer_footwear = data['id_summer_footwear']
        working.id_head_size = data['id_head_size']
        working.id_gas_mask_size = data['id_gas_mask_size']
        working.id_mask_size = data['id_mask_size']
        working.id_mittens = data['id_mittens']
        working.id_gloves = data['id_gloves']
        valid = work_log.ActionWorking.edit_working(working)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'WorkingPosition':
        work_pos = work_mod.WorkingPosition.query.get(data['idEdit'])
        work_pos.exam_date = data['exam_date']
        work_pos.id_type_commission = data['id_type_commission']
        db.session.add(work_pos)
        db.session.commit()
        valid = work_log.ActionWorkingPosition.edit_record()
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionExamGraphics':
        data = get_dat['dataInput']
        role_inst = work_mod.MemberCommissionExamGraphics.query.get(data['idEdit'])
        role_inst.id_working = data['id_working']
        role_inst.id_std_role = data['id_std_role']
        valid = work_log.ActionMemberCommissionExamGraphics.edit_record(role_inst)
        return jsonify({'valid': valid})

    logger.error('edit_record working_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'Working':
        working = work_mod.Working.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = working.fio
        return jsonify({'title': 'Вы действительно хотите удалить работника?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record working_views error: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Working':
        work_mod.Working.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working.route('/getInfoHead', methods=['POST'])
@login_required
def get_info_head():
    order, list_tab_name = work_log.ActionWorking.info_head()
    return jsonify({'list_tab_name': list_tab_name, 'order': order, 'titleInfo': 'Данные работника:'})


# --------------------------------------------------------------------------------------
@blu_working.route('/getInfo', methods=['POST'])
@login_required
def get_info():
    get_dat = request.get_json()
    id_master = int(get_dat['idMaster'])
    if get_dat['nameTableInBase'] == 'Working':
        order, list_tab_name, fio = work_log.ActionWorking.get_info(id_master=id_master)
        return jsonify({'list_tab_name': list_tab_name, 'order': order, 'titleInfoText': fio})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_working.route('/dropMaster', methods=['POST'])
@login_required
def drop_master_change():
    get_dat = request.get_json()
    id_master = int(get_dat['id_master'])
    drop_field = work_log.ActionWorking.get_slave_drop(id_master=id_master)
    return jsonify({'drop_field': drop_field})


# --------------------------------------------------------------------------------------
@blu_working.route('/exportWorking', methods=['POST'])
@login_required
def export_working():
    global myThread
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportExamGraphics':
        # myThread = Thread(target=exp_pro_siz.export_procuring_siz())
        # myThread.start()

        myThread = Thread(target=exp_exam.export_exam_graphics())
        myThread.start()
        return jsonify({'action': 'stop'})
    if get_dat['exp_info'] == 'exportListWorking':
        # myThread = Thread(target=exp_pro_siz.export_procuring_siz())
        # myThread.start()

        myThread = Thread(target=exp_list.export_list_working())
        myThread.start()
        return jsonify({'action': 'stop'})
