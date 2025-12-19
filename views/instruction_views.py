from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger

import procedure.export_instruction as exp_inst
import logic_models.instruction_logic as inst_log
import models.instruction_models as inst_mod


blu_instruction = Blueprint('instruction',
                            __name__,
                            template_folder='../templates',
                            static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_instruction.route('/', methods=['GET', 'POST'])
@login_required
def instruction_show():
    menu = build_menu(current_user)
    return render_template('instruction.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_instruction.route('/getNameHead', methods=['GET', 'POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        order, list_tab_name = inst_log.ActionInstructionWPD.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        order, list_tab_name = inst_log.ActionQuestionInstruction.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'InstructionNTD':
        order, list_tab_name = inst_log.ActionInstructionNTD.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MemberInstructionCommission':
        order, list_tab_name = inst_log.ActionMemberInstructionCommission.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/changeData', methods=['GET', 'POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        inst_mod.InstructionWPD.page = page
        inst_mod.InstructionWPD.in_page = in_page
        order, data, count = inst_log.ActionInstructionWPD.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        id_instruction = int(get_dat['idMaster'])
        inst_mod.InstructionWPD.page = page
        inst_mod.InstructionWPD.in_page = in_page
        order, data, count = inst_log.ActionQuestionInstruction.get_data_list(id_instruction=id_instruction)
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'InstructionNTD':
        inst_mod.InstructionWPD.page = page
        inst_mod.InstructionWPD.in_page = in_page
        order, data, count = inst_log.ActionInstructionNTD.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'MemberInstructionCommission':
        inst_mod.MemberInstructionCommission.page = page
        inst_mod.MemberInstructionCommission.in_page = in_page
        order, data, count = inst_log.ActionMemberInstructionCommission.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPD':
            order, data, list_tab_name, type_field, drop_field, def_drop = \
                inst_log.ActionInstructionWPD.get_to_add()
            return jsonify({'title': 'Добавляем инструкцию', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        if get_dat['idMaster']:
            if inst_mod.InstructionWPD.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = inst_mod.InstructionWPD.query.filter_by(id=int(get_dat['idMaster'])).first()
                show_master = '(' + master.index_instruction + ') ' + master.name_instruction
            else:
                show_master = ''
            order, data, list_tab_name, type_field, drop_field, def_drop = \
                inst_log.ActionQuestionInstruction.get_to_add()
            return jsonify({'title': 'Добавляем вопрос к инструкции', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': show_master})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'InstructionNTD':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            inst_log.ActionInstructionNTD.get_to_add()
        return jsonify({'title': 'Добавляем нормативный документ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberInstructionCommission':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            inst_log.ActionMemberInstructionCommission.get_to_add()
        return jsonify({'title': 'Добавляем согласованта/утверждающего', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        data = get_dat['dataInput']

        instruction_wpd = inst_mod.InstructionWPD(index_instruction=data['index_instruction'].strip(),
                                                  name_instruction=data['name_instruction'].strip(),
                                                  date_confirmation=data['date_confirmation']
                                                  if data['date_confirmation'] != '' else None,
                                                  id_type_instruction=data['id_type_instruction'],
                                                  id_theme_instruction=data['id_theme_instruction'
                                                  if data['id_theme_instruction'] != 'None' else None])
        valid = inst_log.ActionInstructionWPD.add_instruction(instruction_wpd)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        data = get_dat['dataInput']
        id_master = get_dat['idMaster']
        question = inst_mod.QuestionInstruction(question=data['question'],
                                                id_instruction=id_master)
        valid = inst_log.ActionQuestionInstruction.add_question(question)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'InstructionNTD':
        data = get_dat['dataInput']
        type_doc = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='Внешние').first()
        instruction_prog = inst_mod.InstructionWPD(index_instruction=data['index_instruction'].strip(),
                                                   name_instruction=data['name_instruction'].strip(),
                                                   date_confirmation=None,
                                                   id_type_instruction=type_doc.id,
                                                   id_theme_instruction=data['id_theme_instruction'])
        valid = inst_log.ActionInstructionNTD.add_instruction(instruction_prog)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberInstructionCommission':
        data = get_dat['dataInput']
        list_member = inst_mod.MemberInstructionCommission(id_working=data['id_working'],
                                                           id_std_role=data['id_std_role'],
                                                           access_status=current_user.access_user)
        valid = inst_log.ActionMemberInstructionCommission.new_records(list_member)
        return jsonify({'valid': valid})

    logger.error('new_records instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        order, data, list_tab_name, type_field, drop_field, def_drop = inst_log.ActionInstructionWPD.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем инструкцию', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            inst_log.ActionQuestionInstruction.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем вопрос', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'InstructionNTD':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            inst_log.ActionInstructionNTD.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем нормативный документ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberInstructionCommission':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            inst_log.ActionMemberInstructionCommission.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем комиссию соглосования перечня инструкций', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        data = get_dat['dataInput']
        inst_wpd = inst_mod.InstructionWPD.query.get(data['idEdit'])
        inst_wpd.index_instruction = data['index_instruction'].strip()
        inst_wpd.name_instruction = data['name_instruction'].strip()
        inst_wpd.date_confirmation = data['date_confirmation'] if data['date_confirmation'] != '' else None
        inst_wpd.id_type_instruction = data['id_type_instruction']
        inst_wpd.id_theme_instruction = data['id_theme_instruction'] if data['id_theme_instruction'] != 'None' else None
        valid = inst_log.ActionInstructionWPD.edit_record(inst_wpd)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        data = get_dat['dataInput']
        question = inst_mod.QuestionInstruction.query.get(data['idEdit'])
        question.question = data['question'].strip()
        valid = inst_log.ActionQuestionInstruction.edit_record(question)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'InstructionNTD':
        data = get_dat['dataInput']
        prog_inst = inst_mod.InstructionWPD.query.get(data['idEdit'])
        prog_inst.index_instruction = data['index_instruction'].strip()
        prog_inst.name_instruction = data['name_instruction'].strip()
        prog_inst.id_theme_instruction = data['id_theme_instruction'] if data['id_theme_instruction'] != 'None' else None
        valid = inst_log.ActionInstructionWPD.edit_record(prog_inst)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberInstructionCommission':
        data = get_dat['dataInput']
        role_inst = inst_mod.MemberInstructionCommission.query.get(data['idEdit'])
        role_inst.id_working = data['id_working']
        role_inst.id_std_role = data['id_std_role']
        valid = inst_log.ActionMemberInstructionCommission.edit_record(role_inst)
        return jsonify({'valid': valid})

    logger.error('edit_record instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'InstructionWPD' or get_dat['nameTableInBase'] == 'InstructionNTD':
        instruction_wpd = inst_mod.InstructionWPD.query.filter_by(id=int(get_dat['idDelete'])).first()
        if instruction_wpd.date_confirmation:
            show_date_confirm = instruction_wpd.date_confirmation.strftime("%d.%m.%Y")
        else:
            show_date_confirm = 'не определено'
        name_of_delete = '(' + instruction_wpd.index_instruction + ') ' + \
                         instruction_wpd.name_instruction + ' (' + show_date_confirm + ')'
        return jsonify({'title': 'Вы действительно хотите удалить инструкцию?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})
    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        question_instruction = inst_mod.QuestionInstruction.query.filter_by(id=int(get_dat['idDelete'])).first()
        instruction = inst_mod.InstructionWPD.query.filter_by(id=question_instruction.id_instruction).first()
        return jsonify({'title': 'Вы действительно хотите удалить вопрос: ' + question_instruction.question +
                                 ' из инструкции: ' + instruction.name_instruction,
                        'name_of_delete': '',
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPD' or get_dat['nameTableInBase'] == 'InstructionNTD':
        inst_mod.InstructionWPD.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'QuestionInstruction':
        inst_mod.QuestionInstruction.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record instruction_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/export_list_excel', methods=['GET', 'POST'])
@login_required
def export_list_excel():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportListInstruction':
        exp_inst.export_list_instruction(type_inst='ИОТВ', text_title='инструкций по охране труда по видам работ')
        exp_inst.export_list_instruction(type_inst='ИОТП', text_title='инструкций по охране труда по профессиям')
        return jsonify({'valid': True})

    logger.error('export_excel export_list_excel_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})


# --------------------------------------------------------------------------------------
@blu_instruction.route('/edit_instruction', methods=['GET', 'POST'])
@login_required
def edit_instruction():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'editInstruction':
        date_of_approval = get_dat['date_of_approval']
        exp_inst.edit_instruction(type_inst='ИОТВ', date_of_approval=date_of_approval)
        exp_inst.edit_instruction(type_inst='ИОТП', date_of_approval=date_of_approval)
        return jsonify({'valid': True})

    logger.error('editInstruction export_list_excel_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})
