from app import db, logger
import datetime
import calendar
from sqlalchemy import or_

from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
import models.division_models as div_mod
import logic_models.division_logic as div_log
import logic_models.fixtures_logic as fixt_log
import models.fixtures_models as fixt_mod
import logic_models.isolate_logic as iso_log
import models.isolate_models as iso_mod
import models.working_models as work_mod
import procedure.exp_isolate as exp_excel_iso
import procedure.exp_fixtures as exp_excel


blu_isolate = Blueprint('isolate',
                        __name__,
                        template_folder='/templates',
                        static_folder='/static')


# --------------------------------------------------------------------------------------
@blu_isolate.route('/', methods=['GET', 'POST'])
@login_required
def isolate_show():
    menu = build_menu(current_user)
    return render_template('isolate.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_isolate.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Isolate':
        order, list_tab_name = iso_log.ActionIsolate.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        order, list_tab_name = fixt_log.ActionMemberCommission.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'Division':
        order, list_tab_name = div_log.ActionDivision.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'JournalIsolate':
        order, list_tab_name = iso_log.ActionJournalIsolate.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name isolate_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'Isolate':
        if get_dat['idMaster']:
            id_div = int(get_dat['idMaster'])
            iso_mod.Isolate.page = page
            iso_mod.Isolate.in_page = in_page
            order, data, count = iso_log.ActionIsolate.get_data_list(id_div=id_div)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        fixt_mod.MemberCommissionFixture.page = page
        fixt_mod.MemberCommissionFixture.in_page = in_page
        order, data, count = fixt_log.ActionMemberCommission.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    if get_dat['nameTableInBase'] == 'Division':
        div_mod.Division.page = page
        div_mod.Division.in_page = in_page
        order, data, count = div_log.ActionDivision.get_data_list()
        return jsonify({'order': order, 'data': data, 'count': count})

    if get_dat['nameTableInBase'] == 'JournalIsolate':
        iso_mod.JournalIsolate.page = page
        iso_mod.JournalIsolate.in_page = in_page
        order, data, count = iso_log.ActionJournalIsolate.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    logger.error('get_data_list isolate_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Isolate':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            iso_log.ActionIsolate.get_to_add(id_master=get_dat['idMaster'])
        return jsonify({'title': 'Добавляем шланговый противогаз', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
            fixt_log.ActionMemberCommission.get_to_add()
        return jsonify({'title': 'Определяем комиссию по испытанию средств', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'JournalIsolate':
        order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
            iso_log.ActionJournalIsolate.get_to_add()
        return jsonify({'title': 'Вносим шданговый противогаз в журнал', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add isolate_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Isolate':
        data = get_dat['dataInput']
        div = div_mod.Division.query.filter_by(id=int(data['id_div_isolate'])).first()
        isolate = iso_mod.Isolate(id_div_isolate=div.id,
                                  name_isolate=data['name_isolate'],
                                  inventory_number=data['inventory_number'],
                                  inspection_date=data['inspection_date'] if data['inspection_date'] != '' else None,
                                  inspection_period=data['inspection_period'],
                                  hose_pressure=data['hose_pressure'],
                                  carrying_capacity=data['carrying_capacity'],
                                  test_date=data['test_date'] if data['test_date'] != '' else None,
                                  test_period=data['test_period'],
                                  begin_date=data['begin_date'],
                                  access_status=current_user.access_user)
        valid = iso_log.ActionIsolate.add_records(isolate)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        valid = {}
        data = get_dat['dataInput']
        checklist = get_dat['checkList']
        access = current_user.access_user
        select = fixt_mod.MemberCommissionFixture.query. \
            filter(or_(div_mod.Division.access_status == access,
                       div_mod.Division.access_status == 'all')). \
            join(work_mod.Working, work_mod.Working.id == fixt_mod.MemberCommissionFixture.id_member). \
            filter(work_mod.Working.id_division == div_mod.Division.id).all()
        for member_commission in select:
            boo = True
            for key in checklist:
                if member_commission.id == int(key):
                    boo = False
                    checklist[str(key)] = False
            if boo:
                fixt_mod.MemberCommissionFixture.query.filter_by(id=member_commission.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()

        role = fixt_mod.STDRoleCommissionFixture.query.filter_by(std_role='Председатель комиссии').first()
        chairman_commission = work_mod.Working.query.filter_by(id=data['id_member']).first()
        member = fixt_mod.MemberCommissionFixture(id_member=chairman_commission.id,
                                                  id_role=role.id,
                                                  order_commission=str(data['order_commission']),
                                                  access_status=current_user.access_user)
        valid = fixt_log.ActionMemberCommission.add_member_comission(member)

        role = fixt_mod.STDRoleCommissionFixture.query.filter_by(std_role='Член комиссии').first()
        for key in checklist:
            if checklist[str(key)]:
                member_commission = fixt_mod.MemberCommissionFixture(id_member=int(key),
                                                                     id_role=role.id,
                                                                     order_commission=str(data['order_commission']),
                                                                     access_status=current_user.access_user)
                valid = fixt_log.ActionMemberCommission.add_member_comission(member_commission)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'JournalIsolate':
        checklist = get_dat['checkList']
        data = get_dat['dataInput']
        valid = ({'valid': True})
        access_status = current_user.access_user
        for key in checklist:
            if checklist[str(key)]:
                if data['test_date']:
                    select_iso = iso_mod.Isolate.query.filter_by(id=key).first()
                    test_date = datetime.datetime.strptime(str(data['test_date']), '%Y-%m-%d').date()
                    if data['type_test'] == 'Осмотр':
                        next_inspection_date = add_months(test_date, select_iso.inspection_period)
                        next_inspection_date = next_inspection_date - datetime.timedelta(days=1)
                        select_iso.inspection_date = data['test_date']
                        next_test_date = None
                    else:
                        next_inspection_date = add_months(test_date, select_iso.inspection_period)
                        next_inspection_date = next_inspection_date - datetime.timedelta(days=1)
                        select_iso.test_date = data['test_date']
                        select_iso.inspection_date = data['test_date']
                        next_test_date = add_months(test_date, select_iso.test_period)
                        next_test_date = next_test_date - datetime.timedelta(days=1)

                    db.session.add(select_iso)
                    db.session.commit()
                    division_select = div_mod.Division.query.filter_by(id=select_iso.id_div_isolate).first()
                    show_result_hose_pressure = iso_mod.STDResultIsolate.query. \
                        filter_by(id=data['result_hose_pressure']).first()

                    show_result_inspection = iso_mod.STDResultIsolate.query. \
                        filter_by(id=data['result_inspection']).first()

                    show_result_test_rope = iso_mod.STDResultIsolate.query. \
                        filter_by(id=data['result_test_rope']).first()

                    show_result_test_belt = iso_mod.STDResultIsolate.query. \
                        filter_by(id=data['result_test_belt']).first()

                    journal_rec = iso_mod.JournalIsolate(division=division_select.division,
                                                         name_isolate=select_iso.name_isolate,
                                                         inventory_number=select_iso.inventory_number,
                                                         hose_pressure=select_iso.hose_pressure,
                                                         result_hose_pressure=show_result_hose_pressure.result_isolate,
                                                         carrying_capacity=None if data['type_test'] == 'Осмотр' else
                                                         select_iso.carrying_capacity,
                                                         inspection_date=data['test_date'],
                                                         result_inspection=show_result_inspection.result_isolate,
                                                         next_inspection_date=next_inspection_date,
                                                         test_date=None if data['type_test'] == 'Осмотр' else
                                                         data['test_date'],
                                                         result_test_rope=None if data['type_test'] == 'Осмотр' else
                                                         show_result_test_rope.result_isolate,
                                                         result_test_belt=None if data['type_test'] == 'Осмотр' else
                                                         show_result_test_belt.result_isolate,
                                                         next_test_date=next_test_date,
                                                         begin_date=None if data['type_test'] == 'Осмотр' else
                                                         data['test_date'],
                                                         access_status=access_status)
                    valid = iso_log.ActionJournalIsolate.add_records(journal_rec)
        return jsonify({'valid': valid})

    logger.error('new_records isolate_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'Isolate':
        iso_select = iso_mod.Isolate.query.get(get_dat['idDelete'])
        name_of_delete = iso_select.name_isolate + ' инв.№ ' + iso_select.inventory_number

        return jsonify({'title': 'Вы действительно хотите удалить противогаз?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        member_commission = fixt_mod.MemberCommissionFixture.query.get(get_dat['idDelete'])
        working = work_mod.Working.query.filter_by(id=member_commission.id_member).first()
        name_of_delete = working.fio

        return jsonify({'title': 'Вы действительно хотите удалить данного работника из комиссии?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'JournalIsolate':
        journal_isolate_select = iso_mod.JournalIsolate.query.get(get_dat['idDelete'])
        name_of_delete = journal_isolate_select.name_isolate + ' инв.№ ' + journal_isolate_select.inventory_number + \
                         ' дата испытания: ' + str(journal_isolate_select.test_date)

        return jsonify({'title': 'Вы действительно хотите удалить запись из журнала по противогазам?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record isolate_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Isolate':
        iso_mod.Isolate.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        fixt_mod.MemberCommissionFixture.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
    if get_dat['nameTableInBase'] == 'JournalIsolate':
        iso_mod.JournalIsolate.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record isolate_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'Isolate':
        order, data, list_tab_name, type_field, drop_field, def_drop = iso_log.ActionIsolate.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем данные противогаза', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'JournalIsolate':
        order, data, list_tab_name, type_field, drop_field, def_drop = iso_log.ActionJournalIsolate.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем запись в журнале', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit isolate_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'Isolate':
        isolate = iso_mod.Isolate.query.get(data['idEdit'])
        isolate.name_isolate = data['name_isolate']
        isolate.id_div_isolate = data['id_div_isolate']
        isolate.inventory_number = data['inventory_number']
        isolate.hose_pressure = data['hose_pressure']
        isolate.carrying_capacity = data['carrying_capacity']
        isolate.inspection_period = data['inspection_period']
        isolate.begin_date = data['begin_date']
        isolate.test_period = data['test_period']
        isolate.inspection_date = data['inspection_date'] if data['inspection_date'] else None
        isolate.test_date = data['test_date'] if data['test_date'] else None

        valid = iso_log.ActionIsolate.edit_records(isolate)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'JournalIsolate':
        journal_isolate = iso_mod.JournalIsolate.query.get(data['idEdit'])
        journal_isolate.division = data['division']
        journal_isolate.name_isolate = data['name_isolate']
        journal_isolate.inventory_number = data['inventory_number']
        journal_isolate.hose_pressure = data['hose_pressure']
        journal_isolate.result_hose_pressure = data['result_hose_pressure']
        journal_isolate.carrying_capacity = data['carrying_capacity']
        journal_isolate.inspection_date = data['inspection_date'] if data['inspection_date'] else None
        journal_isolate.result_inspection = data['result_inspection']
        journal_isolate.next_inspection_date = data['next_inspection_date'] if data['next_inspection_date'] else None
        journal_isolate.test_date = data['test_date'] if data['test_date'] else None
        journal_isolate.result_test_rope = data['result_test_rope']
        journal_isolate.result_test_belt = data['result_test_belt']
        journal_isolate.next_test_date = data['next_test_date'] if data['next_test_date'] else None
        journal_isolate.begin_date = data['begin_date'] if data['begin_date'] else None

        valid = iso_log.ActionJournalIsolate.edit_records(journal_isolate)
        return jsonify({'valid': valid})

    logger.error('edit_record isolate_views: ' + get_dat['nameTableInBase'])
    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_isolate.route('/export_excel', methods=['GET', 'POST'])
@login_required
def export_excel():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportJournalIsolate':
        exp_excel_iso.export_journal_isolate(begin_date=get_dat['begin_date'], end_date=get_dat['end_date'])
        return jsonify({'action': 'success'})
    if get_dat['exp_info'] == 'exportListFixture':
        exp_excel.export_list_fixtures()
        return jsonify({'action': 'success'})

    logger.error('export_excel isolate_views: ' + get_dat['exp_info'])
    return jsonify({'action': 'success'})


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)
