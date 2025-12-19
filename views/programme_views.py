from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger
from sqlalchemy import and_

import logic_models.programme_logic as prog_log
import models.programme_learning_models as prog_mod
import models.instruction_models as inst_mod
import logic_models.subject_logic as subj_log
import models.subject_models as subj_mod
import procedure.exp_programme_word as exp_word
import procedure.exp_programme_instruction as pg_inst
import procedure.calculate_time_programme as calc_time


blu_programme = Blueprint('programme',
                          __name__,
                          template_folder='../templates',
                          static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_programme.route('/', methods=['GET', 'POST'])
@login_required
def programme_show():
    menu = build_menu(current_user)
    return render_template('programme_learning.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_programme.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'Subject':
        order, list_tab_name = subj_log.ActionSubject.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        order, list_tab_name = prog_log.ActionProgramme.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
        order, list_tab_name = prog_log.ActionMemberCommissionProgramme.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'ListPositionInProgramme':
        order, list_tab_name = prog_log.ActionListPositionInProgramme.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'ThemeInProgramme':
        order, list_tab_name = prog_log.ActionThemeInProgramme.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'TimeInstructionInTheme':
        order, list_tab_name = prog_log.ActionTimeInstructionInTheme.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name programme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'Subject':
        subj_mod.Subject.page = page
        subj_mod.Subject.in_page = in_page
        order, data, count = subj_log.ActionSubject.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        if get_dat['idMaster']:
            prog_mod.ProgrammeLearning.page = page
            prog_mod.ProgrammeLearning.in_page = in_page
            data, order, count = prog_log.ActionProgramme.get_data_list(id_subj=get_dat['idMaster'])
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'false'})

    if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
        if get_dat['idMaster']:
            prog_mod.MemberCommissionProgramme.page = page
            prog_mod.MemberCommissionProgramme.in_page = in_page
            data, order, count = prog_log.ActionMemberCommissionProgramme.get_data_list(
                id_programme_learning=get_dat['idMaster'])
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'false'})

    if get_dat['nameTableInBase'] == 'ListPositionInProgramme':
        if get_dat['idMaster']:
            prog_mod.ListPositionInProgramme.page = page
            prog_mod.ListPositionInProgramme.in_page = in_page
            data, order, count = prog_log.ActionListPositionInProgramme.get_data_list(
                id_programme_learning=get_dat['idMaster'])
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'false'})

    if get_dat['nameTableInBase'] == 'ThemeInProgramme':
        if get_dat['idMaster']:
            prog_mod.ThemeInProgramme.page = page
            prog_mod.ThemeInProgramme.in_page = in_page
            data, order, count = prog_log.ActionThemeInProgramme.get_data_list(
                id_programme_learning=get_dat['idMaster'])
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'false'})

    if get_dat['nameTableInBase'] == 'TimeInstructionInTheme':
        if get_dat['idMaster']:
            prog_mod.TimeInstructionInTheme.page = page
            prog_mod.TimeInstructionInTheme.in_page = in_page
            data, order, count = prog_log.ActionTimeInstructionInTheme.get_data_list(
                id_master=get_dat['idMaster'])
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'false'})

    # if get_dat['nameTableInBase'] == 'InstructionInProgramme':
    #     if get_dat['idMaster']:
    #         prog_mod.InstructionInProgramme.page = page
    #         prog_mod.InstructionInProgramme.in_page = in_page
    #         data, order, count = prog_log.ActionInstructionInProgramme.get_data_list(
    #             id_programme=get_dat['idMaster'])
    #         return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    #     else:
    #         return jsonify({'show': 'false'})

    logger.error('get_data_list programme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        if get_dat['idMaster']:
            if subj_mod.Subject.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = subj_mod.Subject.query.filter_by(id=int(get_dat['idMaster'])).first()
            else:
                master = None
            order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
                prog_log.ActionProgramme.get_to_add()
            return jsonify({'title': 'Добавляем программу', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'drops': drop_field, 'defDrop': def_drop, 'master': 'в объект: ' + master.name_subject})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'ThemeInProgramme':
        if get_dat['idMaster']:
            master = prog_mod.ProgrammeLearning.query.filter_by(id=int(get_dat['idMaster'])).first()
            show_master = master.name_programme
            order, data, list_tab_name, type_field, check_list, def_drop = \
                prog_log.ActionThemeInProgramme.get_to_add(id_master=get_dat['idMaster'])
            return jsonify(
                {'title': 'Наличие тем в программе:', 'data': data, 'order': order,
                 'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                 'defDrop': def_drop, 'master': show_master})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'ListPositionInProgramme':
        if get_dat['idMaster']:
            master = prog_mod.ProgrammeLearning.query.filter_by(id=int(get_dat['idMaster'])).first()
            show_master = master.name_programme
            order, data, list_tab_name, type_field, check_list, def_drop = \
                prog_log.ActionListPositionInProgramme.get_to_add(id_master=get_dat['idMaster'])
            return jsonify(
                {'title': 'Связываем профессии с программой:', 'data': data, 'order': order,
                 'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                 'defDrop': def_drop, 'master': show_master})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
        if get_dat['idMaster']:
            order, data, list_tab_name, type_field, check_list, def_drop = \
                prog_log.ActionMemberCommissionProgramme.get_to_add(id_master=get_dat['idMaster'])
            return jsonify({'title': 'Добавляем членов комисии', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': ''})
        else:
            return jsonify({'error': 'Не определена вставка'})


    logger.error('get_info_to_add programme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        data = get_dat['dataInput']

        programme_learning = prog_mod.ProgrammeLearning(index_programme=data['index_programme'],
                                                        name_programme=data['name_programme'].strip(),
                                                        id_type_programme=data['id_type_programme'],
                                                        id_kind_programme=data['id_kind_programme'],
                                                        id_subject=get_dat['idMaster'],
                                                        access_status=current_user.access_user)
        valid = prog_log.ActionProgramme.new_records(programme_learning)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
        checklist = get_dat['checkList']
        id_master = get_dat['idMaster']
        select = prog_mod.MemberCommissionProgramme.query.filter_by(id_programme_learning=id_master).all()
        for commission in select:
            boo = False
            for key in checklist:
                if commission.id_member == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                prog_mod.MemberCommissionProgramme.query.filter_by(id=commission.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = prog_mod.MemberCommissionProgramme(id_programme_learning=id_master,
                                                           id_member=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = prog_log.ActionMemberCommissionProgramme.valid()
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'ListPositionInProgramme':
        id_master = get_dat['idMaster']
        checklist = get_dat['checkList']
        select_list = prog_mod.ListPositionInProgramme.query.filter_by(id_programme_learning=id_master).all()
        for div_pos_item in select_list:
            boo = False
            for key in checklist:
                if div_pos_item.id_div_position == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                prog_mod.ListPositionInProgramme.query.filter_by(id=div_pos_item.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = prog_mod.ListPositionInProgramme(id_programme_learning=id_master,
                                                         id_div_position=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = prog_log.ActionListPositionInProgramme.valid()
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'ThemeInProgramme':
        id_master = get_dat['idMaster']
        checklist = get_dat['checkList']
        select_list = prog_mod.ThemeInProgramme.query.filter_by(id_programme_learning=id_master).all()
        for theme_item in select_list:
            boo = False
            for key in checklist:
                if theme_item.id_std_theme_inst_wpd == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                prog_mod.ThemeInProgramme.query.filter_by(id=theme_item.id).delete(
                    synchronize_session='evaluate')
                prog_mod.TimeInstructionInTheme.query.filter_by(id_theme_in_programme=theme_item.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        for key in checklist:
            if checklist[str(key)]:
                item_theme_in_programme = prog_mod.ThemeInProgramme(id_programme_learning=id_master,
                                                                    id_std_theme_inst_wpd=key)
                db.session.add(item_theme_in_programme)
                db.session.commit()
                # Сюда и в другие места необходимо вставить код по добавлению инструкций к программам обучения
                select_instruction = inst_mod.InstructionWPD.query. \
                    order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
                    join(prog_mod.ListPositionInProgramme,
                         prog_mod.ListPositionInProgramme.id_programme_learning == id_master). \
                    join(prog_mod.InstructionForDivPos,
                         prog_mod.InstructionForDivPos.id_div_position ==
                         prog_mod.ListPositionInProgramme.id_div_position). \
                    filter(and_(inst_mod.InstructionWPD.id_theme_instruction == item_theme_in_programme.id_std_theme_inst_wpd,
                                inst_mod.InstructionWPD.id == prog_mod.InstructionForDivPos.id_instruction)). \
                    all()
                if select_instruction:
                    for item_instruction in select_instruction:
                        time_instruction_in_theme = prog_mod.TimeInstructionInTheme(id_instruction=item_instruction.id,
                                                                                    id_theme_in_programme=item_theme_in_programme.id,
                                                                                    access_status=current_user.access_user)
                        db.session.add(time_instruction_in_theme)
                        db.session.commit()
        # if boo:
        #     db.session.commit()
        valid = prog_log.ActionThemeInProgramme.valid()
        return jsonify({'valid': valid})

    logger.error('new_records programme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            prog_log.ActionProgramme.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем наименование программы', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            prog_log.ActionMemberCommissionProgramme.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем роль работника согласование/утверждение', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'ThemeInProgramme':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            prog_log.ActionThemeInProgramme.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем время темы в программе', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'TimeInstructionInTheme':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            prog_log.ActionTimeInstructionInTheme.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем время на инструкцию', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit programme_learning_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        data = get_dat['dataInput']
        prog_learning = prog_mod.ProgrammeLearning.query.get(data['idEdit'])
        prog_learning.index_programme = data['index_programme']
        prog_learning.name_programme = data['name_programme'].strip()
        prog_learning.id_type_programme = data['id_type_programme']
        prog_learning.id_kind_programme = data['id_kind_programme']
        valid = prog_log.ActionProgramme.edit_record(prog_learning)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'ThemeInProgramme':
        data = get_dat['dataInput']
        theme_in_programme = prog_mod.ThemeInProgramme.query.get(data['idEdit'])
        theme_in_programme.time_in_theme = data['time_in_theme']
        db.session.add(theme_in_programme)
        db.session.commit()
        valid = prog_log.ActionThemeInProgramme.valid()
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'TimeInstructionInTheme':
        data = get_dat['dataInput']
        prog_inst = prog_mod.TimeInstructionInTheme.query.get(data['idEdit'])
        # 1: No
        # 2: Yes
        valid = {}
        valid.update({'valid': False})
        prog_inst.time_in_lesson = data['time_in_lesson']
        prog_inst.change_time = True if data['change_time'] == '2' else False
        valid = prog_log.ActionTimeInstructionInTheme.edit_record(prog_inst)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionProgramme':
        data = get_dat['dataInput']
        member_role = prog_mod.MemberCommissionProgramme.query.get(data['idEdit'])
        member_role.id_role = data['id_role']
        valid = prog_log.ActionMemberCommissionProgramme.valid(member_role)
        return jsonify({'valid': valid})

    logger.error('edit_record programme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        programme_select = prog_mod.ProgrammeLearning.query.get(get_dat['idDelete'])
        name_of_delete = 'Программу №' + str(programme_select.index_programme) + ' ' + programme_select.name_programme

        return jsonify({'title': 'Вы действительно хотите удалить программу?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record programme_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ProgrammeLearning':
        prog_mod.ProgrammeLearning.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record programme_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_programme.route('/export_excel', methods=['GET', 'POST'])
@login_required
def export_excel():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportProgrammeInstruction':
        pg_inst.export_programme_instruction()
        return jsonify({'valid': True})
    if get_dat['exp_info'] == 'exportProgrammeAssert':
        pg_inst.export_programme_assert()
        return jsonify({'valid': True})

    logger.error('export_excel programme_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})


# --------------------------------------------------------------------------------------
@blu_programme.route('/export_word', methods=['GET', 'POST'])
@login_required
def export_word():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportProgrammeLearning':
        exp_word.export_programme_learning()
        return jsonify({'valid': True})

    logger.error('export_excel programme_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})


# --------------------------------------------------------------------------------------
@blu_programme.route('/auto_calculate_time', methods=['GET', 'POST'])
@login_required
def auto_calculate_time():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'autoCalculateInstruction':
        calc_time.auto_calculate_time_instruction()
        return jsonify({'valid': True})
    if get_dat['exp_info'] == 'autoMixInstructionInProgramme':
        calc_time.mix_instruction_in_programme()
        return jsonify({'valid': True})

    logger.error('auto_calculate_time programme_learning_views: ', get_dat['exp_info'])
    return jsonify({'action': 'success'})
