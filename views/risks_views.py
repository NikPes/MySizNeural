from app import db, logger
from datetime import datetime
import os

from config import basedir
from flask import render_template, request, Blueprint, jsonify
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
import models.risks_model as ris_mod
import logic_models.risks_logic as ris_log
import procedure.exp_even_card as exp_evn
import procedure.exp_manag_plane as exp_plan


blu_risks = Blueprint('risks',
                        __name__,
                        template_folder='/templates',
                        static_folder='/static')


# --------------------------------------------------------------------------------------
@blu_risks.route('/', methods=['GET', 'POST'])
@login_required
def risks_show():
    menu = build_menu(current_user)
    return render_template('risks.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_risks.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        order, list_tab_name = ris_log.ActionThemeRisksList.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    if get_dat['nameTableInBase'] == 'RisksList':
        order, list_tab_name = ris_log.ActionRisksList.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        order, list_tab_name = ris_log.ActionRisksListEvent.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    if get_dat['nameTableInBase'] == 'CardRisksListEvent':
        order, list_tab_name = ris_log.ActionCardRisksListEvent.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    if get_dat['nameTableInBase'] == 'EventForDivPos':
        order, list_tab_name = ris_log.ActionEventForDivPos.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    if get_dat['nameTableInBase'] == 'MemberCommissionRisk':
        order, list_tab_name = ris_log.ActionMemberCommissionRisk.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})

    logger.error('get_head_name risks_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        ris_mod.ThemeRisksList.page = page
        ris_mod.ThemeRisksList.in_page = in_page
        order, data, count = ris_log.ActionThemeRisksList.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    if get_dat['nameTableInBase'] == 'RisksList':
        ris_mod.RisksList.page = page
        ris_mod.RisksList.in_page = in_page
        data, order, count = ris_log.ActionRisksList.get_data_list(id_theme=get_dat['idMaster'])
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        ris_mod.RisksListEvent.page = page
        ris_mod.RisksListEvent.in_page = in_page
        data, order, count = ris_log.ActionRisksListEvent.get_data_list(id_risks=get_dat['idMaster'])
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    if get_dat['nameTableInBase'] == 'CardRisksListEvent':
        ris_mod.RisksListEvent.page = page
        ris_mod.RisksListEvent.in_page = in_page
        data, order, count = ris_log.ActionCardRisksListEvent.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    if get_dat['nameTableInBase'] == 'EventForDivPos':
        ris_mod.EventForDivPos.page = page
        ris_mod.EventForDivPos.in_page = in_page
        order, data, count = ris_log.ActionEventForDivPos.get_data_list(id_event=get_dat['idMaster'])
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    if get_dat['nameTableInBase'] == 'MemberCommissionRisk':
        ris_mod.MemberCommissionRisk.page = page
        ris_mod.MemberCommissionRisk.in_page = in_page
        order, data, count = ris_log.ActionMemberCommissionRisk.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    logger.error('get_data_list risks_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        order, data, list_tab_name, type_field, drop_field, def_drop = ris_log.ActionThemeRisksList.get_to_add()
        return jsonify({'title': 'Добавляем тему рисков', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'RisksList':
        if get_dat['idMaster']:
            order, data, list_tab_name, type_field, drop_field, def_drop = ris_log.ActionRisksList.get_to_add()
            return jsonify({'title': 'Добавляем риск в тему', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': ''})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        if get_dat['idMaster']:
            order, data, list_tab_name, type_field, drop_field, def_drop = ris_log.ActionRisksListEvent.get_to_add()
            return jsonify({'title': 'Добавляем опасное событие к риску', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': ''})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'EventForDivPos':
        if get_dat['idMaster']:
            if ris_mod.RisksListEvent.query.filter_by(id=int(get_dat['idMaster'])).first():
                event = ris_mod.RisksListEvent.query.filter_by(id=int(get_dat['idMaster'])).first()
                # Получаем связанные данные
                risks_list = ris_mod.RisksList.query.get(event.id_risks_list)
                theme_risks_list = ris_mod.ThemeRisksList.query.get(risks_list.id_theme_risks)

                # Формируем строку для id_risks_list
                show_risks_list = (f"{theme_risks_list.name_theme_risks_list} - "
                                   f"{risks_list.name_risks_list} - "
                                   f"{event.name_dangerous_event} / "
                                   f"{event.name_source_danger}") if risks_list else 'None'

                # Формируем индекс опасного события
                event_index = (f"{theme_risks_list.index_theme_risks_list}"
                               f"{risks_list.index_risks_list}"
                               f"{event.index_dangerous_event}")

                show_master = '(' + event_index + ') ' + show_risks_list
            else:
                show_master = ''
            order, data, list_tab_name, type_field, check_list, def_drop = \
                ris_log.ActionEventForDivPos.get_to_add(id_event=get_dat['idMaster'])
            return jsonify({'title': 'Привязываем профессии к событиям:', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                            'defDrop': def_drop, 'master': show_master})
        else:
            return jsonify({'error': 'Не определена вставка'})

    if get_dat['nameTableInBase'] == 'MemberCommissionRisk':
        order, data, list_tab_name, type_field, check_list, def_drop = \
            ris_log.ActionMemberCommissionRisk.get_to_add()
        return jsonify({'title': 'Утверждающие документы', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'check_list': check_list,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_info_to_add risks_views: ', get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        data = get_dat['dataInput']

        risks_theme = ris_mod.ThemeRisksList(index_theme_risks_list=data['index_theme_risks_list'].strip(),
                                             name_theme_risks_list=data['name_theme_risks_list'].strip(),
                                             access_status=current_user.access_user)
        valid = ris_log.ActionThemeRisksList.add_records(risks_theme)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'RisksList':
        data = get_dat['dataInput']

        risks_theme = ris_mod.RisksList(id_theme_risks=get_dat['idMaster'],
                                        index_risks_list=data['index_risks_list'].strip(),
                                        name_risks_list=data['name_risks_list'].strip())
        valid = ris_log.ActionRisksList.add_records(risks_theme)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        data = get_dat['dataInput']

        dangerous_event = ris_mod.RisksListEvent(id_risks_list=get_dat['idMaster'],
                                                 index_dangerous_event=data['index_dangerous_event'].strip(),
                                                 name_dangerous_event=data['name_dangerous_event'].strip())
        valid = ris_log.ActionRisksListEvent.add_records(dangerous_event)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'EventForDivPos':
        id_master = get_dat['idMaster']
        checklist = get_dat['checkList']
        select_list = ris_mod.EventForDivPos.query.\
            filter(ris_mod.EventForDivPos.id_event == id_master).\
            filter(ris_mod.EventForDivPos.access_status == current_user.access_user).all()
        for div_pos_item in select_list:
            boo = False
            for key in checklist:
                if div_pos_item.id_div_position == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                ris_mod.EventForDivPos.query.filter_by(id=div_pos_item.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = ris_mod.EventForDivPos(id_event=id_master,
                                               id_div_position=key,
                                               access_status=current_user.access_user)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = ris_log.ActionEventForDivPos.valid()
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionRisk':
        checklist = get_dat['checkList']
        select = ris_mod.MemberCommissionRisk.query.filter_by(access_status=current_user.access_user).all()
        for commission in select:
            boo = False
            for key in checklist:
                if commission.id_member == int(key):
                    boo = True
                    checklist[str(key)] = False
            if not boo:
                ris_mod.MemberCommissionRisk.query.filter_by(id=commission.id).delete(
                    synchronize_session='evaluate')
                db.session.commit()
        boo = False
        for key in checklist:
            if checklist[str(key)]:
                boo = True
                table = ris_mod.MemberCommissionRisk(access_status=current_user.access_user,
                                                     id_member=key)
                db.session.add(table)
        if boo:
            db.session.commit()
        valid = ris_log.ActionMemberCommissionRisk.valid()
        return jsonify({'valid': valid})

    logger.error('new_records risks_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            ris_log.ActionThemeRisksList.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем наименование темы', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'RisksList':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            ris_log.ActionRisksList.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем риск', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            ris_log.ActionRisksListEvent.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем опасное событие', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'CardRisksListEvent':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            ris_log.ActionCardRisksListEvent.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Редактируем оценку события', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'MemberCommissionRisk':
        order, data, list_tab_name, type_field, drop_field, def_drop = \
            ris_log.ActionMemberCommissionRisk.get_to_edit(id_edit=id_edit)
        return jsonify({'title': 'Что утверждает', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    logger.error('get_to_edit risks_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    data = get_dat['dataInput']
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        theme_risks = ris_mod.ThemeRisksList.query.get(data['idEdit'])
        theme_risks.index_theme_risks_list = data['index_theme_risks_list'].strip()
        theme_risks.name_theme_risks_list = data['name_theme_risks_list'].strip()
        valid = ris_log.ActionThemeRisksList.edit_records(theme_risks)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'RisksList':
        risks_list = ris_mod.RisksList.query.get(data['idEdit'])
        risks_list.index_risks_list = data['index_risks_list'].strip()
        risks_list.name_risks_list = data['name_risks_list'].strip()
        valid = ris_log.ActionRisksList.edit_records(risks_list)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        dangerous_event = ris_mod.RisksListEvent.query.get(data['idEdit'])
        dangerous_event.index_dangerous_event = data['index_dangerous_event'].strip()
        dangerous_event.name_dangerous_event = data['name_dangerous_event'].strip()
        valid = ris_log.ActionRisksListEvent.edit_records(dangerous_event)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'CardRisksListEvent':
        severity_damage = int(ris_mod.STDWeightingFactor.query.get(data['severity_damage']).weighting_factor)
        probability_occurrence = int(ris_mod.STDWeightingFactor.query.get(data['probability_occurrence']).weighting_factor)
        dangerous_event = ris_mod.RisksListEvent.query.get(data['idEdit'])
        dangerous_event.consequences = data['consequences'].strip()
        dangerous_event.severity_damage = data['severity_damage']
        dangerous_event.probability_occurrence = data['probability_occurrence']
        dangerous_event.value_risk_indicator = severity_damage * probability_occurrence
        dangerous_event.level_professional_risk = data['level_professional_risk']
        dangerous_event.risk_acceptability = data['risk_acceptability']
        dangerous_event.existing_measures = data['existing_measures']
        valid = ris_log.ActionCardRisksListEvent.edit_records(dangerous_event)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'MemberCommissionRisk':
        data = get_dat['dataInput']
        member_role = ris_mod.MemberCommissionRisk.query.get(data['idEdit'])
        member_role.id_role = data['id_role']
        valid = ris_log.ActionMemberCommissionRisk.valid(member_role)
        return jsonify({'valid': valid})

    logger.error('edit_record risks_views: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        theme_risks = ris_mod.ThemeRisksList.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = theme_risks.name_theme_risks_list
        return jsonify({'title': 'Вы действительно хотите удалить тему?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'RisksList':
        risks_list = ris_mod.RisksList.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = risks_list.name_risks_list
        return jsonify({'title': 'Вы действительно хотите удалить опасность?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        dangerous_event = ris_mod.RisksListEvent.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = dangerous_event.name_dangerous_event
        return jsonify({'title': 'Вы действительно хотите удалить опасное событие?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    logger.error('info_delete_record risks_views error: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'ThemeRisksList':
        ris_mod.ThemeRisksList.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    if get_dat['nameTableInBase'] == 'RisksList':
        ris_mod.RisksList.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    if get_dat['nameTableInBase'] == 'RisksListEvent':
        ris_mod.RisksListEvent.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    logger.error('delete_record risks_views error: ' + get_dat['nameTableInBase'])
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/work_risks_file', methods=['POST'])
@login_required
def work_risks_file():
    file = request.files.get('file')
    work_com = request.form.get('work_com')
    if work_com == 'importRisks':
        if file:
            time = datetime.strftime(datetime.now(), "%H-%M-%S")
            place_file = os.path.join(basedir, 'upload', f'temp_{time}.txt')

            # Сохраняем файл
            file.save(place_file)
            ris_log.ActionCardRisksListEvent.import_risks(file_path=place_file)

            return jsonify({'action': 'success'})
        else:
            return jsonify({'error': 'Файл не предоставлен'}), 400


    logger.error('work_risks_file risks_views error: ')
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_risks.route('/work_risks', methods=['POST'])
@login_required
def work_risks():
    get_dat = request.get_json()
    if get_dat['work_com'] == 'link_export_card_identify':
        exp_evn.export_even_card()
        return jsonify({'action': 'success'})

    if get_dat['work_com'] == 'link_export_management_plane':
        exp_plan.export_management_plane()
        return jsonify({'action': 'success'})


    logger.error('work_risks_file risks_views error: ')
    return jsonify({'error': 'Что то пошло не так :('})
