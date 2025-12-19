from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db

import models.group_siz_models as siz_mod
import logic_models.group_siz_logic as siz_log
import logic_models.working_logic as work_log


blu_replace_siz = Blueprint('replace_siz',
                            __name__,
                            template_folder='../templates',
                            static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_replace_siz.route('/', methods=['GET', 'POST'])
@login_required
def replace_siz_show():
    if current_user.status_user == 'root':
        menu = build_menu(current_user)
        return render_template('replace_siz.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_replace_siz.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSizToReplace':
        list_tab_name, order = siz_log.ActionGroupSizToReplace.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'ReplacementSiz':
        list_tab_name, order = siz_log.ActionReplacementSiz.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_replace_siz.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSizToReplace':
        in_page = int(get_dat['in_page'])
        page = int(get_dat['page'])
        siz_mod.GroupSizToReplace.page = page
        siz_mod.GroupSizToReplace.in_page = in_page
        data, order, count = siz_log.ActionGroupSizToReplace.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})
    if get_dat['nameTableInBase'] == 'ReplacementSiz':
        id_master_siz = int(get_dat['idMaster'])
        if id_master_siz != -1:
            in_page = int(get_dat['in_page'])
            page = int(get_dat['page'])
            siz_mod.ReplacementSiz.page = page
            siz_mod.ReplacementSiz.in_page = in_page
            data, order, count = siz_log.ActionReplacementSiz.get_data_list(id_master_siz=id_master_siz)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_replace_siz.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSizToReplace':
        order, data, list_tab_name, type_field, check_list,\
                            def_drop = siz_log.ActionGroupSizToReplace.get_to_add()
        return jsonify({'title': 'Редактируем перечень СИЗ', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'defDrop': def_drop,
                        'master': 'под замену'})
    if get_dat['nameTableInBase'] == 'ReplacementSiz':
        if get_dat['idMaster']:
            if siz_mod.GroupSizToReplace.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = siz_mod.GroupSizToReplace.query.filter_by(id=int(get_dat['idMaster'])).first()
                if siz_mod.AllSiz.query.filter_by(id=master.id_siz).first():
                    all_siz = siz_mod.AllSiz.query.filter_by(id=master.id_siz).first()
                    order, data, list_tab_name, type_field, check_list, \
                    def_drop = siz_log.ActionReplacementSiz.get_to_add(id_master=get_dat['idMaster'])
                    return jsonify({'title': 'Редактируем перечень альтернативных СИЗ', 'data': data, 'order': order,
                                    'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                                    'defDrop': def_drop,
                                    'master': 'для: ' + '(' +
                                              work_log.ActionSTDGender.get_gender(id_item=all_siz.id_gender_siz) +
                                              ') ' + all_siz.siz_name + ' (ОТТ: "' + all_siz.ott + '")'})

    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_replace_siz.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'GroupSizToReplace':
        checklist = get_dat['checkList']
        select = siz_mod.GroupSizToReplace.query.all()
        for siz_in_replace in select:
            boo = False
            for key in checklist:
                if siz_in_replace.id_siz == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                siz_mod.GroupSizToReplace.query.\
                    filter_by(id=siz_in_replace.id_siz).delete(synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = siz_mod.GroupSizToReplace(id_siz=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = siz_log.ActionGroupSizToReplace.valid()
        return jsonify({'valid': valid})
    if get_dat['nameTableInBase'] == 'ReplacementSiz':
        checklist = get_dat['checkList']
        id_master = get_dat['idMaster']
        select = siz_mod.ReplacementSiz.query.filter_by(id_group_siz_replace=id_master).all()
        for siz_in_replace in select:
            boo = False
            for key in checklist:
                if siz_in_replace.id_siz == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                siz_mod.ReplacementSiz.query.\
                    filter_by(id=siz_in_replace.id).delete(synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = siz_mod.ReplacementSiz(id_group_siz_replace=id_master,
                                               id_siz=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = siz_log.ActionReplacementSiz.valid()
        return jsonify({'valid': valid})
    return jsonify({'error': 'Что то пошло не так :('})
