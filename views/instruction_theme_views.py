from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger

import logic_models.instruction_theme_logic as inst_theme_log
import models.instruction_models as inst_mod


blu_instruction_theme = Blueprint('instruction_theme',
                                  __name__,
                                  template_folder='../templates',
                                  static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/', methods=['GET', 'POST'])
@login_required
def instruction_theme_show():
    menu = build_menu(current_user)
    return render_template('instruction_theme.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
        order, list_tab_name = inst_theme_log.ActionInstructionTheme.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
        inst_mod.STDThemeInstWPD.page = page
        inst_mod.STDThemeInstWPD.in_page = in_page
        order, data, count = inst_theme_log.ActionInstructionTheme.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
            order, data, list_tab_name, type_field, drop_field, def_drop = \
                inst_theme_log.ActionInstructionTheme.get_to_add()
            return jsonify({'title': 'Добавляем тему инструкций', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
        data = get_dat['dataInput']

        inst_theme = inst_mod.STDThemeInstWPD(index_theme=data['index_theme'],
                                              theme_instruction=data['theme_instruction'].strip())
        valid = inst_theme_log.ActionInstructionTheme.new_records(inst_theme)
        return jsonify({'valid': valid})

    logger.error('new_records instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            inst_theme_log.ActionInstructionTheme.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем тему инструкций', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
        data = get_dat['dataInput']
        inst_theme = inst_mod.STDThemeInstWPD.query.get(data['idEdit'])
        inst_theme.index_theme = data['index_theme']
        inst_theme.theme_instruction = data['theme_instruction'].strip()
        inst_theme.time_in_theme_school = data['time_in_theme_school'] if data['time_in_theme_school'] != '' else 0
        inst_theme.time_in_theme_briefing = data['time_in_theme_briefing'] if data['time_in_theme_briefing'] != '' else 0
        inst_theme.percent_time_practice = data['percent_time_practice'] if data['percent_time_practice'] != '' else 0
        valid = inst_theme_log.ActionInstructionTheme.edit_record(inst_theme)
        return jsonify({'valid': valid})

    logger.error('edit_record instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
        inst_theme = inst_mod.STDThemeInstWPD.query.filter_by(id=int(get_dat['idDelete'])).first()
        return jsonify({'title': 'Вы действительно хотите удалить тему для инструкций: ' + inst_theme.theme_instruction,
                        'name_of_delete': '',
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_instruction_theme.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'STDThemeInstWPD':
        inst_mod.STDThemeInstWPD.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record instruction_theme_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})
