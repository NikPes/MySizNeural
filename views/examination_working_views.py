from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from app import db, logger
from sqlalchemy import or_, and_

import models.examination_working_model as exam_mod
import models.working_models as work_mod
import logic_models.examination_working_logic as exam_log


blu_examination_working = Blueprint('examination_working',
                                    __name__,
                                    template_folder='../templates',
                                    static_folder='../static')


# --------------------------------------------------------------------------------------
@blu_examination_working.route('/', methods=['GET', 'POST'])
@login_required
def examination_working_show():
    menu = build_menu(current_user)
    return render_template('examination_working.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_examination_working.route('/getNameHead', methods=['GET', 'POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ExaminationWorking':
        order, list_tab_name = exam_log.ActionExaminationWorking.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'MemberCommissionExamination':
        order, list_tab_name = exam_log.ActionMemberCommissionExamination.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationInner':
        order, list_tab_name = exam_log.ActionEditMemberCommissionExaminationInner.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationOuter':
        order, list_tab_name = exam_log.ActionEditMemberCommissionExaminationOuter.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name examination_working_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_examination_working.route('/changeData', methods=['GET', 'POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'ExaminationWorking':
        exam_mod.ExaminationWorking.page = page
        exam_mod.ExaminationWorking.in_page = in_page
        order, data, count = exam_log.ActionExaminationWorking.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    if get_dat['nameTableInBase'] == 'MemberCommissionExamination':
        id_div = int(get_dat['idMaster'])
        if id_div != -1:
            exam_mod.MemberCommissionExamination.page = page
            exam_mod.MemberCommissionExamination.in_page = in_page
            order, data, count = exam_log.ActionMemberCommissionExamination.get_data_list(id_div=id_div)
            return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})
        else:
            return jsonify({'show': 'true'})

    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationInner':
        exam_mod.EditMemberCommissionExamination.page = page
        exam_mod.EditMemberCommissionExamination.in_page = in_page
        order, data, count = exam_log.ActionEditMemberCommissionExaminationInner.get_data_list()
        return jsonify({'order': order, 'data': data, 'count': count})

    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationOuter':
        exam_mod.EditMemberCommissionExamination.page = page
        exam_mod.EditMemberCommissionExamination.in_page = in_page
        order, data, count = exam_log.ActionEditMemberCommissionExaminationOuter.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    logger.error('get_data_list examination_working_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_examination_working.route('/get_info_to_add', methods=['GET', 'POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()

    if get_dat['nameTableInBase'] == 'ExaminationWorking':
        order, data, list_tab_name, type_field, check_list, def_drop = \
            exam_log.ActionExaminationWorking.get_to_add()
        return jsonify({'title': 'Проводим проверку знаний с записью в электронный журнал', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationInner':
        order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
            exam_log.ActionEditMemberCommissionExaminationInner.get_to_add()
        return jsonify({'title': 'Определяем комиссию объекта', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationOuter':
        order, data, list_tab_name, type_field, check_list, drop_field, def_drop = \
            exam_log.ActionEditMemberCommissionExaminationOuter.get_to_add()
        return jsonify({'title': 'Определяем комиссию филиала', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'drops': drop_field, 'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add examination_working_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_examination_working.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ExaminationWorking':
        data = get_dat['dataInput']
        checklist = get_dat['checkList']
        responses = exam_log.ActionExaminationWorking.new_records(data=data, checklist=checklist)
        return jsonify({'valid': responses})

    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationInner':
        data = get_dat['dataInput']
        checklist = get_dat['checkList']
        access = current_user.access_user
        select_object = work_mod.STDTypeExamCommission.query.filter_by(type_commission='объект').first()
        select = exam_mod.EditMemberCommissionExamination.query. \
            filter(and_(exam_mod.EditMemberCommissionExamination.access_status == current_user.access_user,
                        exam_mod.EditMemberCommissionExamination.id_std_type_commission_exam == select_object.id)).\
            join(work_mod.Working, work_mod.Working.id == exam_mod.EditMemberCommissionExamination.id_working). \
            all()
        for member_commission in select:
            boo = True
            for key in checklist:
                if member_commission.id == int(key):
                    boo = False
                    checklist[str(key)] = False
            if boo:
                exam_mod.EditMemberCommissionExamination.query.filter_by(id=member_commission.id).delete(synchronize_session='evaluate')
                db.session.commit()

        role = exam_mod.STDRoleCommissionExamination.query.filter_by(std_role='Председатель комиссии').first()
        chairman_commission = work_mod.Working.query.filter_by(id=data['id_working']).first()
        member = exam_mod.EditMemberCommissionExamination(id_working=chairman_commission.id,
                                                          id_std_role_commission_exam=role.id,
                                                          id_std_type_commission_exam=select_object.id,
                                                          writ_date=str(data['writ_date']),
                                                          access_status=access)
        valid = exam_log.ActionEditMemberCommissionExaminationInner.add_member_comission(member)

        role = exam_mod.STDRoleCommissionExamination.query.filter_by(std_role='Член комиссии').first()
        for key in checklist:
            if checklist[str(key)]:
                member_commission = exam_mod.EditMemberCommissionExamination(id_working=int(key),
                                                                             id_std_role_commission_exam=role.id,
                                                                             id_std_type_commission_exam=select_object.id,
                                                                             writ_date=str(data['writ_date']),
                                                                             access_status=access)
                valid = exam_log.ActionEditMemberCommissionExaminationInner.add_member_comission(member_commission)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'EditMemberCommissionExaminationOuter':
        valid = {}
        data = get_dat['dataInput']
        checklist = get_dat['checkList']
        access = current_user.access_user
        select_object = work_mod.STDTypeExamCommission.query.filter_by(type_commission='филиал').first()
        select = exam_mod.EditMemberCommissionExamination.query. \
            filter(and_(exam_mod.EditMemberCommissionExamination.access_status == current_user.access_user,
                        exam_mod.EditMemberCommissionExamination.id_std_type_commission_exam == select_object.id)).\
            join(work_mod.Working, work_mod.Working.id == exam_mod.EditMemberCommissionExamination.id_working). \
            all()
        for member_commission in select:
            boo = True
            for key in checklist:
                if member_commission.id == int(key):
                    boo = False
                    checklist[str(key)] = False
            if boo:
                exam_mod.EditMemberCommissionExamination.query.filter_by(id=member_commission.id).delete(synchronize_session='evaluate')
                db.session.commit()

        role = exam_mod.STDRoleCommissionExamination.query.filter_by(std_role='Председатель комиссии').first()
        chairman_commission = work_mod.Working.query.filter_by(id=data['id_working']).first()
        member = exam_mod.EditMemberCommissionExamination(id_working=chairman_commission.id,
                                                          id_std_role_commission_exam=role.id,
                                                          id_std_type_commission_exam=select_object.id,
                                                          writ_date=str(data['writ_date']),
                                                          access_status=access)
        valid = exam_log.ActionEditMemberCommissionExaminationInner.add_member_comission(member)

        role = exam_mod.STDRoleCommissionExamination.query.filter_by(std_role='Член комиссии').first()
        for key in checklist:
            if checklist[str(key)]:
                member_commission = exam_mod.EditMemberCommissionExamination(id_working=int(key),
                                                                             id_std_role_commission_exam=role.id,
                                                                             id_std_type_commission_exam=select_object.id,
                                                                             writ_date=str(data['writ_date']),
                                                                             access_status=access)
                valid = exam_log.ActionEditMemberCommissionExaminationOuter.add_member_comission(member_commission)
        return jsonify({'valid': valid})

    logger.error('new_records examination_working_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})