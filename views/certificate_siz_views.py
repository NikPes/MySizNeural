from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger

import models.group_siz_models as siz_mod
import logic_models.group_siz_logic as siz_log


blu_certificate_siz = Blueprint('certificate_siz',
                                __name__,
                                template_folder='../templates',
                                static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_certificate_siz.route('/', methods=['GET', 'POST'])
@login_required
def certificate_siz_show():
    menu = build_menu(current_user)
    # for item in menu:
    #     if item.href == 'certificate_siz.certificate_siz_show':
    #         return
    return render_template('certificate_siz.html', menu=menu)
    # return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_certificate_siz.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'CertificateSiz':
        list_tab_name, order = siz_log.ActionCertificateSiz.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_certificate_siz.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'CertificateSiz':
        in_page = int(get_dat['in_page'])
        page = int(get_dat['page'])
        siz_mod.AllSiz.page = page
        siz_mod.AllSiz.in_page = in_page
        data, order, count = siz_log.ActionCertificateSiz.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    logger.error('wrong received nameTableInBase: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_certificate_siz.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'CertificateSiz':
        order, data, list_tab_name, type_field, drop_field, def_drop, name_in_title = \
            siz_log.ActionCertificateSiz.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем сертификат СИЗ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': name_in_title})
    logger.error('wrong get to edit: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_certificate_siz.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'CertificateSiz':
        data = get_dat['dataInput']
        all_siz = siz_mod.AllSiz.query.get(data['idEdit'])
        all_siz.certificate = data['certificate']
        if data['end_certificate'] != '':
            date = data['end_certificate']
        else:
            date = None
        all_siz.end_certificate = date
        valid = siz_log.ActionCertificateSiz.edit_record(all_siz)
        return jsonify({'valid': valid})

    logger.error('wrong edit record: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})