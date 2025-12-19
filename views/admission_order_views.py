from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger


import models.admission_order_models as ad_order_mod
import logic_models.admission_order_logic as ad_order_log
import procedure.exp_admission_order as exp_ad_order


blu_admission_order = Blueprint('admission_order',
                                __name__,
                                template_folder='../templates',
                                static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_admission_order.route('/', methods=['GET', 'POST'])
@login_required
def admission_order_show():
    menu = build_menu(current_user)
    return render_template('admission_order.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_admission_order.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'AdmissionOrder':
        order, list_tab_name = ad_order_log.ActionAdmissionOrder.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'FactoryInOrder':
        order, list_tab_name = ad_order_log.ActionFactoryInOrder.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MeasuresInFactory':
        order, list_tab_name = ad_order_log.ActionMeasuresInFactory.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name admission_order_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'AdmissionOrder':
        ad_order_mod.AdmissionOrder.page = page
        ad_order_mod.AdmissionOrder.in_page = in_page
        order, data, count = ad_order_log.ActionAdmissionOrder.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list admission_order_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'AdmissionOrder':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            ad_order_log.ActionAdmissionOrder.get_to_add()
        return jsonify({'title': 'Добавляем наряд', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add admission_order_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'AdmissionOrder':
        data = get_dat['dataInput']
        # div = div_mod.Division.query.filter_by(id=int(data['id_div_fixtures'])).first()
        # fixtures = fixt_mod.Fixtures(id_div_fixtures=div.id,
        #                              fixtures=data['fixtures'],
        #                              inventory_number=data['inventory_number'],
        #                              carrying_capacity=data['carrying_capacity'],
        #                              production_repairs=data['production_repairs'],
        #                              begin_date=data['begin_date'],
        #                              inspection=data['inspection'],
        #                              static_test=data['static_test'],
        #                              dynamic_test=data['dynamic_test'],
        #                              test_date=data['test_date'] if data['test_date'] != '' else None,
        #                              result_test=data['result_test'],
        #                              periodicity_test=data['periodicity_test'],
        #                              form_act=data['form_act'],
        #                              access_status=current_user.access_user)
        # valid = fixt_log.ActionFixtures.add_records(fixtures)
        return jsonify({'valid': valid})

    logger.error('new_records admission_order_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_admission_order.route('/export_admission_order', methods=['GET', 'POST'])
@login_required
def export_admission_order():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportAdmissionOrder':
        exp_ad_order.export_admission_order(begin_number=get_dat['begin_number'], end_number=get_dat['end_number'])
        return jsonify({'action': 'success'})

    logger.error('export_admission_order admission_order_views: ' + get_dat['exp_info'])
    return jsonify({'action': 'success'})
