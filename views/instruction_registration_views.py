from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
import datetime
import calendar

from procedure.menu_nav import build_menu
from app import db, logger
import procedure.export_instruction as exp_inst
import logic_models.instruction_registration_logic as inst_reg_log
import models.instruction_models as inst_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log


blu_instruction_registration = Blueprint('instruction_registration',
                                         __name__,
                                         template_folder='../templates',
                                         static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/', methods=['GET', 'POST'])
@login_required
def instruction_registration_show():
    menu = build_menu(current_user)
    return render_template('instruction_registration.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        order, list_tab_name = inst_reg_log.ActionInstructionWPD.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'JournalInstructionPWD':
        order, list_tab_name = inst_reg_log.ActionJournalInstructionPWD.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name instruction_registration_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        inst_mod.InstructionWPD.page = page
        inst_mod.InstructionWPD.in_page = in_page
        order, data, count = inst_reg_log.ActionInstructionWPD.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'JournalInstructionPWD':
        inst_mod.JournalInstructionPWD.page = page
        inst_mod.JournalInstructionPWD.in_page = in_page
        order, data, count = inst_reg_log.ActionJournalInstructionPWD.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list instruction_registration_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()

    if get_dat['nameTableInBase'] == 'JournalInstructionPWD':
        order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
            inst_reg_log.ActionJournalInstructionPWD.get_to_add()
        return jsonify({'title': 'Вносим инструкции в журнал', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add instruction_registration_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()

    if get_dat['nameTableInBase'] == 'JournalInstructionPWD':
        checklist = get_dat['checkList']
        data = get_dat['dataInput']
        for key in checklist:
            item_working = work_mod.Working.query.filter_by(id=data['accounting_person']).first()
            position_working = work_log.ActionWorking.get_position_working(item_working, 'Основная')
            fio = item_working.fio.split()
            fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
            person_show = position_working.position + ' ' + fio_show
            instr_select = inst_mod.InstructionWPD.query.filter_by(id=key).first()

            try:
                date = datetime.datetime.strptime(data['date_records'], '%Y-%m-%d').date()
            except:
                data['date_records'] = datetime.date.today()
                date = data['date_records']

            journal_rec = inst_mod.JournalInstructionPWD(date_records=data['date_records'],
                                                         name_instruction=instr_select.name_instruction,
                                                         index_instruction=instr_select.index_instruction,
                                                         date_confirmation=instr_select.date_confirmation,
                                                         date_plane_verification=add_months(date, 6) - datetime.
                                                         timedelta(days=1),
                                                         accounting_person=person_show,
                                                         access_status=current_user.access_user)

            db.session.add(journal_rec)
        db.session.commit()
        valid = inst_reg_log.ActionJournalInstructionPWD.add_records()
        return jsonify({'valid': valid})

    logger.error('new_records instruction_registration_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []

    if get_dat['nameTableInBase'] == 'JournalInstructionPWD':
        journal_inst_select = inst_mod.JournalInstructionPWD.query.get(get_dat['idDelete'])
        name_of_delete = str(journal_inst_select.date_records) + ' (' + journal_inst_select.index_instruction + \
                         ') ' + journal_inst_select.name_instruction

        return jsonify(
            {'title': 'Вы действительно хотите удалить запись из журнала учета инструкций',
             'name_of_delete': name_of_delete,
             'data': data,
             'infoDelete': False})

    logger.error('info_delete_record instruction_registration_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'JournalInstructionPWD':
        inst_mod.JournalInstructionPWD.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record instruction_registration_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_registration.route('/export_list_excel', methods=['GET', 'POST'])
@login_required
def export_list_excel():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportRegistrationInstruction':
        exp_inst.export_registration_instruction(begin_date=get_dat['begin_date'], end_date=get_dat['end_date'])
        return jsonify({'valid': True})
    if get_dat['exp_info'] == 'exportDeliveryInstruction':
        exp_inst.export_delivery_instruction(begin_date=get_dat['begin_date'], end_date=get_dat['end_date'])
        return jsonify({'valid': True})
    if get_dat['exp_info'] == 'exportAcquaintanceInstruction':
        exp_inst.export_acquaintance_instruction()
        return jsonify({'valid': True})

    logger.error('export_excel instruction_registration_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)
