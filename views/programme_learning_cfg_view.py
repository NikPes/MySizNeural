from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger

import logic_models.programme_learning_cfg_logic as prog_le_cfg_log
import models.programme_learning_models as prog_mod
import models.instruction_models as inst_mod


blu_programme_learning_cfg = Blueprint('programme_learning_cfg',
                                       __name__,
                                       template_folder='../templates',
                                       static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_programme_learning_cfg.route('/', methods=['GET', 'POST'])
@login_required
def programme_learning_cfg_show():
    menu = build_menu(current_user)
    return render_template('programme_learning_cfg.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_programme_learning_cfg.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        order, list_tab_name = prog_le_cfg_log.ActionProgrammeLearningCfgInstructionWPD.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'InstructionWPDForDivPos':
        order, list_tab_name = prog_le_cfg_log.ActionInstructionWPDForDivPos.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'InstructionNTD':
        order, list_tab_name = prog_le_cfg_log.ActionProgrammeLearningCfgInstructionNTD.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'InstructionNTDForDivPos':
        order, list_tab_name = prog_le_cfg_log.ActionInstructionWPDForDivPos.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name programme_learning_cfg: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme_learning_cfg.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'InstructionWPD':
        inst_mod.InstructionWPD.page = page
        inst_mod.InstructionWPD.in_page = in_page
        order, data, count = prog_le_cfg_log.ActionProgrammeLearningCfgInstructionWPD.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'InstructionWPDForDivPos':
        id_instruction = int(get_dat['idMaster'])
        prog_mod.InstructionForDivPos.page = page
        prog_mod.InstructionForDivPos.in_page = in_page
        order, data, count = prog_le_cfg_log.ActionInstructionWPDForDivPos.get_data_list(id_instruction=id_instruction)
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'InstructionNTD':
        inst_mod.InstructionWPD.page = page
        inst_mod.InstructionWPD.in_page = in_page
        order, data, count = prog_le_cfg_log.ActionProgrammeLearningCfgInstructionNTD.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'InstructionNTDForDivPos':
        id_instruction = int(get_dat['idMaster'])
        prog_mod.InstructionForDivPos.page = page
        prog_mod.InstructionForDivPos.in_page = in_page
        order, data, count = prog_le_cfg_log.ActionInstructionWPDForDivPos.get_data_list(id_instruction=id_instruction)
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list programme_learning_cfg: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme_learning_cfg.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPDForDivPos' or \
            get_dat['nameTableInBase'] == 'InstructionNTDForDivPos':
        if get_dat['idMaster']:
            if inst_mod.InstructionWPD.query.filter_by(id=int(get_dat['idMaster'])).first():
                instr = inst_mod.InstructionWPD.query.filter_by(id=int(get_dat['idMaster'])).first()
                show_master = '(' + instr.index_instruction + ') ' + instr.name_instruction
            else:
                show_master = ''
            order, data, list_tab_name, type_field, check_list, def_drop = \
                prog_le_cfg_log.ActionInstructionWPDForDivPos.get_to_add(id_instruction=get_dat['idMaster'])
            return jsonify({'title': 'Привязываем профессии к инструкции:', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': show_master})
        else:
            return jsonify({'error': 'Не определена вставка'})

    logger.error('get_info_to_add programme_learning_cfg: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme_learning_cfg.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'InstructionWPDForDivPos' or \
            get_dat['nameTableInBase'] == 'InstructionNTDForDivPos':
        id_master = get_dat['idMaster']
        checklist = get_dat['checkList']
        select_list = prog_mod.InstructionForDivPos.query.\
            filter(prog_mod.InstructionForDivPos.id_instruction == id_master).\
            filter(prog_mod.InstructionForDivPos.access_status == current_user.access_user).all()
        for div_pos_item in select_list:
            boo = False
            for key in checklist:
                if div_pos_item.id_div_position == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                prog_mod.InstructionForDivPos.query.filter_by(id=div_pos_item.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = prog_mod.InstructionForDivPos(id_instruction=id_master,
                                                      id_div_position=key,
                                                      access_status=current_user.access_user)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = prog_le_cfg_log.ActionInstructionWPDForDivPos.valid()
        return jsonify({'valid': valid})
#
#     if get_dat['nameTableInBase'] == 'InstructionInProgramme':
#         checklist = get_dat['checkList']
#         id_master = get_dat['idMaster']
#         select = prog_mod.InstructionInProgramme.query.filter_by(id_programme=id_master).all()
#         for inst_in_programme in select:
#             boo = False
#             for key in checklist:
#                 if inst_in_programme.id_instruction == int(key):
#                     boo = True
#                     checklist[str(key)] = False
#             if not boo:
#                 prog_mod.InstructionInProgramme.query.filter_by(id=inst_in_programme.id).delete(
#                     synchronize_session='evaluate')
#                 db.session.commit()
#         boo = False
#         for key in checklist:
#             if checklist[str(key)]:
#                 boo = True
#                 table = prog_mod.InstructionInProgramme(id_programme=id_master,
#                                                         id_instruction=key)
#                 db.session.add(table)
#         if boo:
#             db.session.commit()
#         valid = prog_log.ActionInstructionInProgramme.valid()
#         return jsonify({'valid': valid})
#
#     if get_dat['nameTableInBase'] == 'ListPositionInProgramme':
#         id_master = get_dat['idMaster']
#         checklist = get_dat['checkList']
#         select_list = prog_mod.ListPositionInProgramme.query.filter_by(id_programme_learning=id_master).all()
#         for div_pos_item in select_list:
#             boo = False
#             for key in checklist:
#                 if div_pos_item.id_div_position == int(key):
#                     boo = True
#                     checklist[str(key)] = False
#             if not boo:
#                 prog_mod.ListPositionInProgramme.query.filter_by(id=div_pos_item.id).delete(
#                     synchronize_session='evaluate')
#                 db.session.commit()
#         boo = False
#         for key in checklist:
#             if checklist[str(key)]:
#                 boo = True
#                 table = prog_mod.ListPositionInProgramme(id_programme_learning=id_master,
#                                                          id_div_position=key)
#                 db.session.add(table)
#         if boo:
#             db.session.commit()
#         valid = prog_log.ActionListPositionInProgramme.valid()
#         return jsonify({'valid': valid})
#
#     if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
#         checklist = get_dat['checkList']
#         id_master = get_dat['idMaster']
#         select = prog_mod.MemberCommissionProgramme.query.filter_by(id_programme_learning=id_master).all()
#         for commission in select:
#             boo = False
#             for key in checklist:
#                 if commission.id_member == int(key):
#                     boo = True
#                     checklist[str(key)] = False
#             if not boo:
#                 prog_mod.MemberCommissionProgramme.query.filter_by(id=commission.id).delete(
#                     synchronize_session='evaluate')
#                 db.session.commit()
#         boo = False
#         for key in checklist:
#             if checklist[str(key)]:
#                 boo = True
#                 table = prog_mod.MemberCommissionProgramme(id_programme_learning=id_master,
#                                                            id_member=key)
#                 db.session.add(table)
#         if boo:
#             db.session.commit()
#         valid = prog_log.ActionMemberCommissionProgramme.valid()
#         return jsonify({'valid': valid})
#
#     logger.error('new_records programme_views: ' + get_dat['nameTableInBase'])
#     return jsonify({'error': 'Что то пошло не так :('})
#
#
# # --------------------------------------------------------------------------------------
# @blu_programme.route('/getToEdit', methods=['POST'])
# @login_required
# def get_to_edit():
#     get_dat = request.get_json()
#     id_edit = get_dat['idEdit']
#     if get_dat['nameTableInBase'] == 'ProgrammeLearning':
#         order, data, list_tab_name, type_field, drop_field, def_drop = \
#             prog_log.ActionProgramme.get_to_edit(id_edit=id_edit)
#         return jsonify({'title': 'Редактируем наименование программы', 'data': data, 'order': order,
#                         'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
#                         'defDrop': def_drop, 'master': ''})
#
#     if get_dat['nameTableInBase'] == 'InstructionInProgramme':
#         order, data, list_tab_name, type_field, drop_field, def_drop = \
#             prog_log.ActionInstructionInProgramme.get_to_edit(id_edit=id_edit)
#         return jsonify({'title': 'Редактируем время на инструкцию', 'data': data, 'order': order,
#                         'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
#                         'defDrop': def_drop, 'master': ''})
#
#     if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
#         order, data, list_tab_name, type_field, drop_field, def_drop = \
#             prog_log.ActionMemberCommissionProgramme.get_to_edit(id_edit=id_edit)
#         return jsonify({'title': 'Редактируем роль работника согласование/утверждение', 'data': data, 'order': order,
#                         'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
#                         'defDrop': def_drop, 'master': ''})
#
#     logger.error('get_to_edit programme_learning_views: ' + get_dat['nameTableInBase'])
#     return jsonify({'error': 'Что то пошло не так :('})
#
#
# # --------------------------------------------------------------------------------------
# @blu_programme.route('/edit', methods=['POST'])
# @login_required
# def edit_record():
#     get_dat = request.get_json()
#     if get_dat['nameTableInBase'] == 'ProgrammeLearning':
#         data = get_dat['dataInput']
#         prog_learning = prog_mod.ProgrammeLearning.query.get(data['idEdit'])
#         prog_learning.index_programme = data['index_programme']
#         prog_learning.name_programme = data['name_programme'].strip()
#         prog_learning.time_in_programme = data['time_in_programme']
#         prog_learning.id_type_programme = data['id_type_programme']
#         prog_learning.id_kind_programme = data['id_kind_programme']
#         valid = prog_log.ActionProgramme.edit_record(prog_learning)
#         return jsonify({'valid': valid})
#     if get_dat['nameTableInBase'] == 'InstructionInProgramme':
#         data = get_dat['dataInput']
#         prog_inst = prog_mod.InstructionInProgramme.query.get(data['idEdit'])
#         # all_programme:
#         # 1: No
#         # 2: Yes
#         # type_programme_edit:
#         # 1: learning
#         # 2: briefing
#         # 3: all
#         valid = {}
#         valid.update({'valid': False})
#         if data['all_programme'] == '1':
#             prog_inst.time_in_lesson = data['time_in_lesson']
#             prog_inst.change_time = True if data['change_time'] == '2' else False
#             valid = prog_log.ActionInstructionInProgramme.edit_record(prog_inst)
#             return jsonify({'valid': valid})
#         if data['all_programme'] == '2':
#             if data['type_programme_edit'] == '1':
#                 select_type = prog_mod.STDTypeProgramme.query.filter_by(type_programme='Обучение').first()
#                 select_inst = prog_mod.InstructionInProgramme.query.\
#                     join(prog_mod.ProgrammeLearning,
#                          prog_mod.ProgrammeLearning.access_status == current_user.access_user). \
#                     filter(prog_mod.ProgrammeLearning.id_type_programme == select_type.id).\
#                     filter(and_(prog_mod.InstructionInProgramme.id_instruction == prog_inst.id_instruction,
#                                 prog_mod.InstructionInProgramme.id_programme == prog_mod.ProgrammeLearning.id)).all()
#
#             elif data['type_programme_edit'] == '2':
#                 select_type = prog_mod.STDTypeProgramme.query.filter_by(type_programme='Инструктаж').first()
#                 select_inst = prog_mod.InstructionInProgramme.query.\
#                     join(prog_mod.ProgrammeLearning,
#                          prog_mod.ProgrammeLearning.access_status == current_user.access_user). \
#                     filter(prog_mod.ProgrammeLearning.id_type_programme == select_type.id).\
#                     filter(and_(prog_mod.InstructionInProgramme.id_instruction == prog_inst.id_instruction,
#                                 prog_mod.InstructionInProgramme.id_programme == prog_mod.ProgrammeLearning.id)).all()
#             else:
#                 select_inst = prog_mod.InstructionInProgramme.query.\
#                     join(prog_mod.ProgrammeLearning,
#                          prog_mod.ProgrammeLearning.access_status == current_user.access_user).\
#                     filter(and_(prog_mod.InstructionInProgramme.id_instruction == prog_inst.id_instruction,
#                                 prog_mod.InstructionInProgramme.id_programme == prog_mod.ProgrammeLearning.id)).all()
#
#             for item_inst in select_inst:
#                 prog_inst = prog_mod.InstructionInProgramme.query.get(item_inst.id)
#                 prog_inst.time_in_lesson = data['time_in_lesson']
#                 prog_inst.change_time = True if data['change_time'] == '2' else False
#                 valid = prog_log.ActionInstructionInProgramme.edit_record(prog_inst)
#             return jsonify({'valid': valid})
#
#         return jsonify({'valid': valid})
#
#     if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
#         data = get_dat['dataInput']
#         member_role = prog_mod.MemberCommissionProgramme.query.get(data['idEdit'])
#         member_role.id_role = data['id_role']
#         valid = prog_log.ActionMemberCommissionProgramme.valid(member_role)
#         return jsonify({'valid': valid})
#
#     logger.error('edit_record programme_views: ' + get_dat['nameTableInBase'])
#     return jsonify({'error': 'Что то пошло не так :('})
#
#
# # --------------------------------------------------------------------------------------
# @blu_programme.route('/delete', methods=['POST'])
# @login_required
# def info_delete_record():
#     get_dat = request.get_json()
#     data = []
#     if get_dat['nameTableInBase'] == 'ProgrammeLearning':
#         programme_select = prog_mod.ProgrammeLearning.query.get(get_dat['idDelete'])
#         name_of_delete = 'Программу №' + str(programme_select.index_programme) + ' ' + programme_select.name_programme
#
#         return jsonify({'title': 'Вы действительно хотите удалить программу?',
#                         'name_of_delete': name_of_delete,
#                         'data': data,
#                         'infoDelete': False})
#
#     logger.error('info_delete_record programme_views: ', get_dat['nameTableInBase'])
#     return jsonify({'error': 'Что то пошло не так :('})
#
#
# # --------------------------------------------------------------------------------------
# @blu_programme.route('/delete_record', methods=['POST'])
# @login_required
# def delete_record():
#     get_dat = request.get_json()
#     if get_dat['nameTableInBase'] == 'ProgrammeLearning':
#         prog_mod.ProgrammeLearning.query.filter_by(id=int(get_dat['idDelete'])).delete(
#             synchronize_session='evaluate')
#         db.session.commit()
#         return jsonify({'action': 'success'})
#
#     logger.error('delete_record programme_views: ', get_dat['nameTableInBase'])
#     return jsonify({'error': 'Что то пошло не так :('})
#
#
# # --------------------------------------------------------------------------------------
# @blu_programme.route('/export_excel', methods=['GET', 'POST'])
# @login_required
# def export_excel():
#     get_dat = request.get_json()
#     if get_dat['exp_info'] == 'exportProgrammeInstruction':
#         pg_inst.export_programme_instruction()
#         return jsonify({'valid': True})
#     if get_dat['exp_info'] == 'exportProgrammeAssert':
#         pg_inst.export_programme_assert()
#         return jsonify({'valid': True})
#
#     logger.error('export_excel programme_views: ', get_dat['exp_info'])
#     return jsonify({'action': 'success'})
#
#
# # --------------------------------------------------------------------------------------
# @blu_programme.route('/export_word', methods=['GET', 'POST'])
# @login_required
# def export_word():
#     get_dat = request.get_json()
#     if get_dat['exp_info'] == 'exportProgrammeLearning':
#         exp_word.export_programme_learning()
#         return jsonify({'valid': True})
#
#     logger.error('export_excel programme_views: ', get_dat['exp_info'])
#     return jsonify({'action': 'success'})
#
#
# # --------------------------------------------------------------------------------------
# @blu_programme.route('/auto_calculate_time', methods=['GET', 'POST'])
# @login_required
# def auto_calculate_time():
#     get_dat = request.get_json()
#     if get_dat['exp_info'] == 'autoCalculateInstruction':
#         calc_time.auto_calculate_time_instruction()
#         return jsonify({'valid': True})
#     if get_dat['exp_info'] == 'autoMixInstructionInProgramme':
#         calc_time.mix_instruction_in_programme()
#         return jsonify({'valid': True})
#
#     logger.error('auto_calculate_time programme_learning_views: ', get_dat['exp_info'])
#     return jsonify({'action': 'success'})
