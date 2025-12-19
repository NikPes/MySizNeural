from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger

import models.manufacture_factory_models as fac_mod
import logic_models.manufacture_factory_logic as fac_log


blu_manufacture_factory = Blueprint('manufacture_factory',
                                    __name__,
                                    template_folder='../templates',
                                    static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/', methods=['GET', 'POST'])
@login_required
def manufacture_factory_show():
    menu = build_menu(current_user)
    if current_user.status_user == 'root' or current_user.status_user == 'admin':
        return render_template('manufacture_factory.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        order, list_tab_name = fac_log.ActionManufactureFactory.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'SafetyMeasures':
        order, list_tab_name = fac_log.ActionSafetyMeasures.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MeasuresInFactory':
        order, list_tab_name = fac_log.ActionMeasuresInFactory.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name manufacture_factory_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        fac_mod.ManufactureFactory.page = page
        fac_mod.ManufactureFactory.in_page = in_page
        order, data, count = fac_log.ActionManufactureFactory.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'MeasuresInFactory':
        fac_mod.MeasuresInFactory.page = page
        fac_mod.MeasuresInFactory.in_page = in_page
        order, data, count = fac_log.ActionMeasuresInFactory.get_data_list(id_factory=get_dat['idMaster'])
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
    if get_dat['nameTableInBase'] == 'SafetyMeasures':
        fac_mod.SafetyMeasures.page = page
        fac_mod.SafetyMeasures.in_page = in_page
        order, data, count = fac_log.ActionSafetyMeasures.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list manufacture_factory_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        order, data, list_tab_name, type_field, drop_field, def_drop = fac_log.ActionManufactureFactory.get_to_add()
        return jsonify({'title': 'Добавляем производственный фактор', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'SafetyMeasures':
        order, data, list_tab_name, type_field, drop_field, def_drop = fac_log.ActionSafetyMeasures.get_to_add()
        return jsonify({'title': 'Добавляем мероприятие #???# должен содержаться в документе docx', 'data': data,
                        'order': order, 'list_tab_name': list_tab_name, 'type_field': type_field,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MeasuresInFactory' and get_dat['idMaster']:
        if fac_mod.ManufactureFactory.query.get(get_dat['idMaster']):
            master = fac_mod.ManufactureFactory.query.get(get_dat['idMaster'])
        else:
            master = None
        order, data, list_tab_name, type_field, check_list,\
                            def_drop = fac_log.ActionMeasuresInFactory.get_to_add(id_master=get_dat['idMaster'])
        return jsonify({'title': 'Редактируем наличие мероприятий', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'defDrop': def_drop, 'master': 'в производственном факторе: ' + master.name_factory})

    logger.error('get_info_to_add manufacture_factory_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        data = get_dat['dataInput']
        factory = fac_mod.ManufactureFactory(name_factory=data['name_factory'],
                                             id_type_order=data['id_type_order']
                                             if data['id_type_order'] != 'null' else None,
                                             on_show=False if data['on_show'] == 'False' else True)
        valid = fac_log.ActionManufactureFactory.new_records(factory)
        return jsonify({'valid': valid})
    if get_dat['nameTableInBase'] == 'SafetyMeasures':
        data = get_dat['dataInput']
        measures = fac_mod.SafetyMeasures(note_measures=data['note_measures'],
                                          id_theme_measures=data['id_theme_measures'],
                                          id_section_in_measures=data['id_section_in_measures'])
        valid = fac_log.ActionSafetyMeasures.new_records(measures)
        return jsonify({'valid': valid})
    if get_dat['nameTableInBase'] == 'MeasuresInFactory':
        checklist = get_dat['checkList']
        id_master = get_dat['idMaster']
        select = fac_mod.MeasuresInFactory.query.filter_by(id_manufacture_factory=id_master).all()
        for measures_in_factory in select:
            boo = False
            for key in checklist:
                if measures_in_factory.id_safety_measures == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                fac_mod.MeasuresInFactory.query.filter_by(id=measures_in_factory.id).delete(synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = fac_mod.MeasuresInFactory(id_manufacture_factory=id_master,
                                                  id_safety_measures=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = fac_log.ActionMeasuresInFactory.valid()
        return jsonify({'valid': valid})

    logger.error('new_records manufacture_factory_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        order, data, list_tab_name, type_field, drop_field, def_drop = fac_log.ActionManufactureFactory.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем данные производственного фактора', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    if get_dat['nameTableInBase'] == 'SafetyMeasures':
        order, data, list_tab_name, type_field, drop_field, def_drop = fac_log.ActionSafetyMeasures.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit manufacture_factory_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        manufacture = fac_mod.ManufactureFactory.query.get(data['idEdit'])
        manufacture.name_factory = data['name_factory']
        manufacture.id_type_order = None if data['id_type_order'] == 'null' else data['id_type_order']
        manufacture.on_show = False if data['on_show'] == 'False' else True

        valid = fac_log.ActionManufactureFactory.edit_records(manufacture)
        return jsonify({'valid': valid})

    logger.error('edit_record manufacture_factory_views: ' + get_dat['nameTableInBase'])
    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        factory_select = fac_mod.ManufactureFactory.query.get(get_dat['idDelete'])
        name_of_delete = factory_select.name_factory

        return jsonify({'title': 'Вы действительно хотите удалить производственный фактор?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})
    if get_dat['nameTableInBase'] == 'SafetyMeasures':
        measures_select = fac_mod.SafetyMeasures.query.get(get_dat['idDelete'])
        name_of_delete = measures_select.note_measures

        return jsonify({'title': 'Вы действительно хотите удалить мероприятие?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'MeasuresInFactory':
        select = fac_mod.MeasuresInFactory.query.get(get_dat['idDelete'])
        measures_select = fac_mod.SafetyMeasures.query.get(select.id_safety_measures)
        factory_select = fac_mod.ManufactureFactory.query.get(select.id_manufacture_factory)
        name_of_delete = '#' + str(measures_select.id) + '# ' + measures_select.note_measures +\
                         ' из ' + factory_select.name_factory

        return jsonify({'title': 'Вы действительно хотите удалить связь мероприятия с производственным фактором?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record manufacture_factory_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_manufacture_factory.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ManufactureFactory':
        fac_mod.ManufactureFactory.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'SafetyMeasures':
        fac_mod.SafetyMeasures.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    if get_dat['nameTableInBase'] == 'MeasuresInFactory':
        fac_mod.MeasuresInFactory.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record manufacture_factory_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})

