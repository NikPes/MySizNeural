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
import models.working_models as work_mod
import procedure.exp_fixtures as exp_excel


blu_fixtures = Blueprint('fixtures',
                         __name__,
                         template_folder='/templates',
                         static_folder='/static')


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/', methods=['GET', 'POST'])
@login_required
def fixtures_show():
    menu = build_menu(current_user)
    return render_template('fixtures.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Fixtures':
        order, list_tab_name = fixt_log.ActionFixtures.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        order, list_tab_name = fixt_log.ActionMemberCommission.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'Division':
        order, list_tab_name = div_log.ActionDivision.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'JournalFixtures':
        order, list_tab_name = fixt_log.ActionJournalFixtures.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'Fixtures':
        id_div = int(get_dat['idMaster'])
        if id_div != -1:
            fixt_mod.Fixtures.page = page
            fixt_mod.Fixtures.in_page = in_page
            order, data, count = fixt_log.ActionFixtures.get_data_list(id_div=id_div)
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

    if get_dat['nameTableInBase'] == 'JournalFixtures':
        fixt_mod.JournalFixtures.page = page
        fixt_mod.JournalFixtures.in_page = in_page
        order, data, count = fixt_log.ActionJournalFixtures.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    logger.error('get_data_list fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Fixtures':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            fixt_log.ActionFixtures.get_to_add(id_master=get_dat['idMaster'])
        return jsonify({'title': 'Добавляем средство защиты и приспособлений', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
            fixt_log.ActionMemberCommission.get_to_add()
        return jsonify({'title': 'Определяем комиссию по испытанию средств', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'JournalFixtures':
        order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
            fixt_log.ActionJournalFixtures.get_to_add()
        return jsonify({'title': 'Вносим средства защиты и приспособлений в журнал', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Fixtures':
        data = get_dat['dataInput']
        div = div_mod.Division.query.filter_by(id=int(data['id_div_fixtures'])).first()
        fixtures = fixt_mod.Fixtures(id_div_fixtures=div.id,
                                     fixtures=data['fixtures'],
                                     inventory_number=data['inventory_number'],
                                     carrying_capacity=data['carrying_capacity'],
                                     production_repairs=data['production_repairs'],
                                     begin_date=data['begin_date'],
                                     inspection=data['inspection'],
                                     static_test=data['static_test'],
                                     dynamic_test=data['dynamic_test'],
                                     test_date=data['test_date'] if data['test_date'] != '' else None,
                                     result_test=data['result_test'],
                                     periodicity_test=data['periodicity_test'],
                                     form_act=data['form_act'],
                                     access_status=current_user.access_user)
        valid = fixt_log.ActionFixtures.add_records(fixtures)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        valid = {}
        data = get_dat['dataInput']
        checklist = get_dat['checkList']
        access = current_user.access_user
        select = fixt_mod.MemberCommissionFixture.query. \
            filter(or_(div_mod.Division.access_status == access,
                       div_mod.Division.access_status == 'all')).\
            join(work_mod.Working, work_mod.Working.id == fixt_mod.MemberCommissionFixture.id_member). \
            filter(work_mod.Working.id_division == div_mod.Division.id).all()
        for member_commission in select:
            boo = True
            for key in checklist:
                if member_commission.id == int(key):
                    boo = False
                    checklist[str(key)] = False
            if boo:
                fixt_mod.MemberCommissionFixture.query.filter_by(id=member_commission.id).delete(synchronize_session='evaluate')
                db.session.commit()

        role = fixt_mod.STDRoleCommissionFixture.query.filter_by(std_role='Председатель комиссии').first()
        chairman_commission = work_mod.Working.query.filter_by(id=data['id_member']).first()
        member = fixt_mod.MemberCommissionFixture(id_member=chairman_commission.id,
                                                  id_role=role.id,
                                                  order_commission=str(data['order_commission']),
                                                  access_status=access)
        valid = fixt_log.ActionMemberCommission.add_member_comission(member)

        role = fixt_mod.STDRoleCommissionFixture.query.filter_by(std_role='Член комиссии').first()
        for key in checklist:
            if checklist[str(key)]:
                member_commission = fixt_mod.MemberCommissionFixture(id_member=int(key),
                                                                     id_role=role.id,
                                                                     order_commission=str(data['order_commission']),
                                                                     access_status=access)
                valid = fixt_log.ActionMemberCommission.add_member_comission(member_commission)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'JournalFixtures':
        checklist = get_dat['checkList']
        data = get_dat['dataInput']
        valid = ({'valid': True})
        access_status = current_user.access_user
        for key in checklist:
            if checklist[str(key)]:
                select_fixt = fixt_mod.Fixtures.query.filter_by(id=key).first()
                if select_fixt.test_date:
                    previous_date = select_fixt.test_date
                else:
                    previous_date = None
                test_reason = fixt_mod.STDTestReason.query.filter_by(id=data['test_reason']).first()
                inspection = fixt_mod.STDYesNo.query.filter_by(id=select_fixt.inspection).first()
                static_test = fixt_mod.STDYesNo.query.filter_by(id=select_fixt.static_test).first()
                dynamic_test = fixt_mod.STDYesNo.query.filter_by(id=select_fixt.dynamic_test).first()
                if data['test_date']:
                    test_date = datetime.datetime.strptime(str(data['test_date']), '%Y-%m-%d').date()
                    next_date = add_months(test_date, select_fixt.periodicity_test)
                    next_date = next_date - datetime.timedelta(days=1)
                    fixtures = fixt_mod.Fixtures.query.filter_by(id=key).first()
                    if data['test_date'] == '1970-01-01' or data['test_date'] is None:
                        fixtures.test_date = None
                    else:
                        fixtures.test_date = data['test_date']
                    db.session.add(fixtures)
                    db.session.commit()
                # else:
                #     next_date = None
                    item_result = fixt_mod.STDResultTest.query.get(int(data['result_test']))
                    if item_result.result_test == 'Эксплуатация запрещена':
                        id_std_result = data['result_test']
                    else:
                        id_std_result = select_fixt.result_test
                    division_select = div_mod.Division.query.filter_by(id=select_fixt.id_div_fixtures).first()
                    journal_rec = fixt_mod.JournalFixtures(division=division_select.division,
                                                           fixtures=select_fixt.fixtures,
                                                           inventory_number=select_fixt.inventory_number,
                                                           carrying_capacity=select_fixt.carrying_capacity,
                                                           previous_test_date=previous_date,
                                                           test_reason=test_reason.reason,
                                                           production_repairs=select_fixt.production_repairs,
                                                           inspection=inspection.yes_no,
                                                           static_test=static_test.yes_no,
                                                           dynamic_test=dynamic_test.yes_no,
                                                           test_date=data['test_date'],
                                                           result_test=id_std_result,
                                                           next_test_date=next_date,
                                                           access_status=access_status,
                                                           form_act=select_fixt.form_act)
                    valid = fixt_log.ActionJournalFixtures.add_records(journal_rec)

        return jsonify({'valid': valid})

    logger.error('new_records fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'Fixtures':
        fixtures_select = fixt_mod.Fixtures.query.get(get_dat['idDelete'])
        name_of_delete = fixtures_select.fixtures + ' инв.№ ' + fixtures_select.inventory_number

        return jsonify({'title': 'Вы действительно хотите удалить средство защиты/приспособления?',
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

    if get_dat['nameTableInBase'] == 'JournalFixtures':
        journal_fixtures_select = fixt_mod.JournalFixtures.query.get(get_dat['idDelete'])
        name_of_delete = journal_fixtures_select.fixtures + ' инв.№ ' + journal_fixtures_select.inventory_number +\
                         ' дата испытания: ' + str(journal_fixtures_select.test_date)

        return jsonify({'title': 'Вы действительно хотите удалить запись из журнала по средствам защиты/приспособления?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Fixtures':
        fixt_mod.Fixtures.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'MemberCommissionFixture':
        fixt_mod.MemberCommissionFixture.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'JournalFixtures':
        fixt_mod.JournalFixtures.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'Fixtures':
        order, data, list_tab_name, type_field, drop_field, def_drop = fixt_log.ActionFixtures.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем средство защиты/приспособления', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'JournalFixtures':
        order, data, list_tab_name, type_field, drop_field, def_drop = fixt_log.ActionJournalFixtures.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем запись в журнале', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'Fixtures':
        fixtures = fixt_mod.Fixtures.query.get(data['idEdit'])
        fixtures.fixtures = data['fixtures']
        fixtures.id_div_fixtures = data['id_div_fixtures']
        fixtures.inventory_number = data['inventory_number']
        fixtures.carrying_capacity = data['carrying_capacity']
        fixtures.production_repairs = data['production_repairs']
        fixtures.begin_date = data['begin_date'] if data['begin_date'] else None
        fixtures.inspection = data['inspection']
        fixtures.static_test = data['static_test']
        fixtures.dynamic_test = data['dynamic_test']
        fixtures.test_date = data['test_date'] if data['test_date'] else None
        fixtures.result_test = data['result_test']
        fixtures.periodicity_test = data['periodicity_test']
        fixtures.form_act = data['form_act']
        valid = fixt_log.ActionFixtures.edit_records(fixtures)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'JournalFixtures':
        journal_fixtures = fixt_mod.JournalFixtures.query.get(data['idEdit'])
        journal_fixtures.division = data['division']
        journal_fixtures.fixtures = data['fixtures']
        journal_fixtures.inventory_number = data['inventory_number']
        journal_fixtures.carrying_capacity = data['carrying_capacity']
        journal_fixtures.previous_test_date = data['previous_test_date'] if data['previous_test_date'] else None
        journal_fixtures.production_repairs = data['production_repairs']
        journal_fixtures.inspection = data['inspection']
        journal_fixtures.static_test = data['static_test']
        journal_fixtures.dynamic_test = data['dynamic_test']
        journal_fixtures.test_date = data['test_date'] if data['test_date'] else None
        journal_fixtures.result_test = data['result_test']
        journal_fixtures.next_test_date = data['next_test_date'] if data['next_test_date'] else None
        journal_fixtures.form_act = data['form_act']

        valid = fixt_log.ActionJournalFixtures.edit_records(journal_fixtures)
        return jsonify({'valid': valid})

    logger.error('edit_record fixtures_views: ', get_dat['nameTableInBase'])
    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_fixtures.route('/export_excel', methods=['GET', 'POST'])
@login_required
def export_excel():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportJournalFixtures':
        exp_excel.export_journal_fixtures(begin_date=get_dat['begin_date'], end_date=get_dat['end_date'])
        return jsonify({'action': 'success'})
    if get_dat['exp_info'] == 'exportListFixture':
        exp_excel.export_list_fixtures()
        return jsonify({'action': 'success'})

    logger.error('export_excel fixtures_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)
