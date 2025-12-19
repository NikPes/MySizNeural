from flask_login import current_user
import models.user_models as users
from sqlalchemy import or_, and_
import datetime
import calendar

import models.division_models as div_mod
import logic_models.division_logic as div_log
import models.group_siz_models as siz_mod
import models.working_models as work_mod
import models.neural_models as neural_mod
import models.subject_models as subj_mod
import logic_models.working_logic as work_log
import models.fixtures_models as fixt_mod
import models.isolate_models as iso_mod
import models.instruction_models as inst_mod
import models.programme_learning_models as prog_mod
import models.admission_order_models as ad_order_mod
import models.manufacture_factory_models as fac_mod
import models.company_contractor_models as com_mod
import models.training_courses_models as train_mod
import models.examination_working_model as exam_mod
import models.risks_model as risk_mod


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)


def generate_drop(table_name=None, id_edit=None):
    drop_field = []
    def_drop = []
    access = current_user.access_user

    if table_name == 'CardRisksListEvent':
        # Получаем текущее событие
        event = risk_mod.RisksListEvent.query.get(id_edit)

        # Тяжесть ущерба
        severity_items = risk_mod.STDWeightingFactor.query.all()
        for item in severity_items:
            drop = {item.id: str(item.weighting_factor)}
            drop_field.append({'severity_damage': drop})
            if event and event.severity_damage == item.id:
                def_drop.append({'severity_damage': str(item.weighting_factor)})

        # Вероятность возникновения
        probability_items = risk_mod.STDWeightingFactor.query.all()
        for item in probability_items:
            drop = {item.id: str(item.weighting_factor)}
            drop_field.append({'probability_occurrence': drop})
            if event and event.probability_occurrence == item.id:
                def_drop.append({'probability_occurrence': str(item.weighting_factor)})

        # Уровень профессионального риска
        level_items = risk_mod.STDLevelRisk.query.all()
        for item in level_items:
            drop = {item.id: item.level_risk}
            drop_field.append({'level_professional_risk': drop})
            if event and event.level_professional_risk == item.id:
                def_drop.append({'level_professional_risk': item.level_risk})

        # Приемлемость риска
        acceptability_items = risk_mod.STDRiskAcceptability.query.all()
        for item in acceptability_items:
            drop = {item.id: item.risk_acceptability}
            drop_field.append({'risk_acceptability': drop})
            if event and event.risk_acceptability == item.id:
                def_drop.append({'risk_acceptability': item.risk_acceptability})

        return drop_field, def_drop

    if table_name == 'STDAdmissionOrder':
        select_enumeration_work = ad_order_mod.STDEnumerationWork.query.all()
        for item in select_enumeration_work:
            select_type_order = ad_order_mod.STDTypeOrder.query.get(item.id_type_order)
            drop = ({item.id: item.name_work + ' (' + select_type_order.name_type_order + ')'})
            drop_field.append({'id_enumeration_workings': drop})

        return drop_field, def_drop

    if table_name == 'STDEnumerationWork':
        select_type_order = ad_order_mod.STDTypeOrder.query.all()
        for item in select_type_order:
            drop = ({item.id: item.name_type_order})
            drop_field.append({'id_type_order': drop})

        return drop_field, def_drop

    if table_name == 'STDRoleCommissionOrder':
        all_role = ad_order_mod.STDRoleCommissionOrder.query.all()
        for item in all_role:
            drop = ({item.id: item.std_role})
            drop_field.append({'id_role': drop})

        return drop_field, def_drop

    if table_name == 'WorkingCompany':
        if current_user.status_user == 'user':
            select_company = com_mod.CompanyContractor.query.\
                filter(com_mod.CompanyContractor.access_status == current_user.access_user).all()
        else:
            select_company = com_mod.CompanyContractor.query.all()
        for item in select_company:
            drop = ({item.id: item.name_company + ' (' + item.store_note + ')'})
            drop_field.append({'id_company': drop})

        select_position = com_mod.AllPositionCompany.query.all()
        for item in select_position:
            drop = ({item.id: item.position})
            drop_field.append({'id_position': drop})
        drop_field = add_electric(drop_field)
        drop_field = add_rating(drop_field)

        select_functional = com_mod.STDFunctional.query.all()
        for item in select_functional:
            drop = ({item.id: item.functional})
            drop_field.append({'id_functional': drop})

        return drop_field, def_drop

    if table_name == 'CompanyContractor':
        select_user = users.User.query.all()
        for item in select_user:
            drop = ({item.id: item.access_user})
            drop_field.append({'access_status': drop})
        return drop_field, def_drop

    if table_name == 'SafetyMeasures':
        select_theme = fac_mod.STDThemeMeasures.query.all()
        for item in select_theme:
            drop = ({item.id: item.theme_measures})
            drop_field.append({'id_theme_measures': drop})
        select_section = fac_mod.STDSectionInMeasures.query.all()
        for item in select_section:
            drop = ({item.id: item.name_section})
            drop_field.append({'id_section_in_measures': drop})
        return drop_field, def_drop

    if table_name == 'ManufactureFactory':
        select_factory = ad_order_mod.STDTypeOrder.query.all()
        drop = ({'True': 'Отобразить'})
        drop_field.append({'on_show': drop})
        drop = ({'False': 'Скрыть'})
        drop_field.append({'on_show': drop})
        for item in select_factory:
            drop = ({item.id: item.name_type_order})
            drop_field.append({'id_type_order': drop})
        return drop_field, def_drop

    if table_name == 'edit_time_instruction':
        drop = ({1: 'Нет'})
        drop_field.append({'change_time': drop})
        drop = ({2: 'Да'})
        drop_field.append({'change_time': drop})

        return drop_field, def_drop

    if table_name == 'JournalInstructionPWD':
        meaning_pos = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
        all_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning_pos.id). \
            filter(or_(div_mod.AllPosition.access_status == current_user.access_user,
                       div_mod.AllPosition.access_status == 'all')). \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()

        for item in all_working:
            drop = ({item.id: item.fio})
            drop_field.append({'accounting_person': drop})
        return drop_field, def_drop

    if table_name == 'RoleListInstruction':
        all_role = inst_mod.STDRoleListInstruction.query.all()
        for item in all_role:
            drop = ({item.id: item.role_list_instruction})
            drop_field.append({'id_std_role': drop})
        meaning_pos = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
        all_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning_pos.id). \
            filter(or_(div_mod.AllPosition.access_status == current_user.access_user,
                       div_mod.AllPosition.access_status == 'all')). \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()

        for item in all_working:
            drop = ({item.id: item.fio})
            drop_field.append({'id_working': drop})
        return drop_field, def_drop

    if table_name == 'MemberCommissionExamGraphics':
        all_role = work_mod.STDRoleListCommissionExam.query.all()
        for item in all_role:
            drop = ({item.id: item.role_list})
            drop_field.append({'id_std_role': drop})
        meaning_pos = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
        all_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning_pos.id). \
            filter(or_(div_mod.AllPosition.access_status == current_user.access_user,
                       div_mod.AllPosition.access_status == 'all')). \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()

        for item in all_working:
            drop = ({item.id: item.fio})
            drop_field.append({'id_working': drop})
        return drop_field, def_drop

    if table_name == 'MemberCommissionProgramme':
        all_role = prog_mod.STDRoleCommissionProgramme.query.all()
        for item in all_role:
            drop = ({item.id: item.name_role})
            drop_field.append({'id_role': drop})

        return drop_field, def_drop

    if table_name == 'MemberCommissionRisk':
        all_role = risk_mod.STDRoleCommissionRisk.query.all()
        for item in all_role:
            drop = ({item.id: item.name_role})
            drop_field.append({'id_role': drop})

        return drop_field, def_drop

    if table_name == 'position_company':
        drop_field = add_meaning_pos(drop_field)
        return drop_field, def_drop

    if table_name == 'all_position':
        drop_field = add_meaning_pos(drop_field)
        all_position_type = div_mod.STDPosType.query.all()
        for item in all_position_type:
            drop = ({item.id: item.pos_type})
            drop_field.append({'id_position_type': drop})
        all_group_siz = siz_mod.GroupSiz.query.distinct(siz_mod.GroupSiz.name_group_siz).all()
        drop = ({'None': 'Не назначать'})
        drop_field.append({'id_group_siz': drop})
        for item in all_group_siz:
            drop = ({item.id: item.name_group_siz})
            drop_field.append({'id_group_siz': drop})
        return drop_field, def_drop

    if table_name == 'ProgrammeLearning':
        all_std_type_prog = prog_mod.STDTypeProgramme.query.all()
        for item in all_std_type_prog:
            drop = ({item.id: item.type_programme})
            drop_field.append({'id_type_programme': drop})

        all_std_kind_prog = prog_mod.STDKindProgramme.query.all()
        for item in all_std_kind_prog:
            drop = ({item.id: item.kind_programme})
            drop_field.append({'id_kind_programme': drop})

        return drop_field, def_drop

    if table_name == 'InstructionWPD':
        all_std_type_inst_wpd = inst_mod.STDTypeInstWPD.query.all()
        for item in all_std_type_inst_wpd:
            if item.type_instruction_wpd != 'Внешние':
                drop = ({item.id: item.type_instruction_wpd})
                drop_field.append({'id_type_instruction': drop})
        all_std_theme_inst_wpd = inst_mod.STDThemeInstWPD.query.\
            order_by(inst_mod.STDThemeInstWPD.index_theme.asc()).\
            all()
        for item in all_std_theme_inst_wpd:
            index_theme = str(item.index_theme) + ' '
            drop = ({item.id: index_theme + item.theme_instruction})
            drop_field.append({'id_theme_instruction': drop})
        drop_field.append({'id_theme_instruction': ({0: 'None'})})
        return drop_field, def_drop

    if table_name == 'MemberCommissionFixture':
        all_working = work_mod.Working.query. \
            filter(or_(div_mod.Division.access_status == access,
                       div_mod.Division.access_status == 'all')). \
            filter(work_mod.Working.id_division == div_mod.Division.id). \
            order_by(work_mod.Working.fio.asc()).all()
        for item in all_working:
            drop = ({item.id: item.fio})
            drop_field.append({'id_member': drop})
        return drop_field, def_drop

    if table_name == 'EditMemberCommissionExamination':
        meaning_pos = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
        all_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning_pos.id). \
            filter(or_(div_mod.AllPosition.access_status == current_user.access_user,
                       div_mod.AllPosition.access_status == 'all')). \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()
        for item in all_working:
            drop = ({item.id: item.fio})
            drop_field.append({'id_working': drop})
        return drop_field, def_drop

    if table_name == 'journal_isolate':
        result_isolate = iso_mod.STDResultIsolate.query.order_by(iso_mod.STDResultIsolate.result_isolate.asc()).all()
        for item in result_isolate:
            drop = ({item.id: item.result_isolate})
            drop_field.append({'result_inspection': drop})
            drop_field.append({'result_hose_pressure': drop})
            drop_field.append({'result_test_belt': drop})
            drop_field.append({'result_test_rope': drop})

        drop = ({'Осмотр': 'Осмотр'})
        drop_field.append({'type_test': drop})

        drop = ({'Испытание': 'Испытание'})
        drop_field.append({'type_test': drop})
        return drop_field, def_drop

    if table_name == 'journal_fixtures':
        form_act = fixt_mod.STDFormAct.query.order_by(fixt_mod.STDFormAct.name_form.asc()).all()
        for item in form_act:
            drop = ({item.id: item.name_form})
            drop_field.append({'form_act': drop})
        reason = fixt_mod.STDTestReason.query.all()
        for item in reason:
            drop = ({item.id: item.reason})
            drop_field.append({'test_reason': drop})
        result_test = fixt_mod.STDResultTest.query.all()
        for item in result_test:
            drop = ({item.id: item.result_test})
            drop_field.append({'result_test': drop})
        return drop_field, def_drop

    if table_name == 'GetAllSIZIkar':
        all_siz = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.siz_name.asc()).all()
        for item in all_siz:
            drop = ({item.id: '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) + ') ' +
                              item.siz_name + ' (ОТТ: "' + item.ott + '")'})
            drop_field.append({'id_all_siz': drop})
        return drop_field, def_drop

    if table_name == 'NeuralLearn':
        all_siz = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.siz_name.asc()).all()
        for item in all_siz:
            drop = ({item.id: '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) + ') ' +
                              item.siz_name + ' (ОТТ: "' + item.ott + '")'})
            drop_field.append({'id_out_name_siz': drop})
        return drop_field, def_drop

    if table_name == 'SizInGroup':
        all_siz = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.siz_name.asc()).all()
        if id_edit:
            group = siz_mod.GroupSiz.query.filter_by(id=id_edit).first()
            for item in all_siz:
                if item.id_gender_siz == group.id_gender or \
                        work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) == 'всем':
                    drop = ({item.id: '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) + ') ' +
                                      item.siz_name + ' (ОТТ: "' + item.ott + '")'})
                    drop_field.append({'id_siz': drop})
            return drop_field, def_drop
        return None, None


    if table_name == 'NeuralSettings':
        item = neural_mod.NeuralSettings.query.filter_by(id=id_edit).first()
        def_drop.append({'settings': str(item.settings)})
        drop = ({'False': 'False'})
        drop_field.append({'settings': drop})
        drop = ({'True': 'True'})
        drop_field.append({'settings': drop})
        return drop_field, def_drop

    if table_name == 'AllSiz':
        if id_edit:
            item = siz_mod.AllSiz.query.filter_by(id=id_edit).first()
            if item.id_gender_siz:
                gen = work_mod.STDGender.query.filter_by(id=item.id_gender_siz).first()
            else:
                gen = work_mod.STDGender.query.first()
            if item.id_type:
                type_siz = siz_mod.STDType.query.filter_by(id=item.id_type).first()
            else:
                type_siz = siz_mod.STDType.query.first()
            if item.id_season:
                seas = siz_mod.STDSeason.query.filter_by(id=item.id_season).first()
            else:
                seas = siz_mod.STDSeason.query.first()
            if item.id_type_size:
                size = siz_mod.STDTypeSize.query.filter_by(id=item.id_type_size).first()
            else:
                size = siz_mod.STDTypeSize.query.first()
            def_drop = ({'id_gender_siz': gen.gender,
                         'id_type': type_siz.type,
                         'id_season': seas.season,
                         'id_type_size': size.type_size})
        # , 'id_season': item.id_season, 'id_type_size': item.id_type_size
        drop_field = add_gender('id_gender_siz', drop_field)
        drop_field = add_type(drop_field)
        drop_field = add_season(drop_field)
        drop_field = add_type_size(drop_field)
        return drop_field, def_drop

    if table_name == 'GroupSiz':
        drop_field = add_gender('id_gender', drop_field)
        if id_edit:
            item = siz_mod.GroupSiz.query.filter_by(id=id_edit).first()
            def_drop.append({'id_gender': item.id_gender})
            return drop_field, def_drop
        return None, None

    if table_name == 'STDGender':
        select = work_mod.STDGender.query.all()
        for item in select:
            drop = ({item.id: item.gender})
            drop_field.append({'id_gender': drop})
        return drop_field, def_drop

    if table_name == 'STDStatusUser':
        std_status_user = users.STDStatusUser.query.all()
        def_drop = ({'status_user': current_user.status_user})
        if current_user.status_user == 'root':
            for item in std_status_user:
                drop = ({item.id: item.status_user})
                drop_field.append({'status_user': drop})
        elif current_user.status_user == 'admin':
            for item in std_status_user:
                if item.status_user != 'root':
                    drop = ({item.id: item.status_user})
                    drop_field.append({'status_user': drop})

        select = subj_mod.Subject.query.all()
        for item in select:
            drop = ({item.id: item.name_subject})
            drop_field.append({'id_subject': drop})
        return drop_field, def_drop

    if table_name == 'pos_working':
        all_position = div_mod.AllPosition.query.all()
        for item in all_position:
            drop = ({item.id: item.position})
            if item.id == id_edit:
                def_drop = ({'id_position': item.position})
            drop_field.append({'id_position': drop})
        return drop_field, def_drop

    if table_name == 'isolate_add':
        if current_user.status_user == 'root':
            division = div_mod.Division.query.all()
        else:
            division = div_mod.Division.query.filter_by(access_status=current_user.access_user).all()

        for item in division:
            drop = ({item.id: item.division})
            drop_field.append({'id_div_isolate': drop})
        return drop_field, def_drop

    if table_name == 'isolate_edit':
        if current_user.status_user == 'root':
            division = div_mod.Division.query.all()
        else:
            division = div_mod.Division.query.filter_by(access_status=current_user.access_user).all()

        for item in division:
            drop = ({item.id: item.division})
            drop_field.append({'id_div_isolate': drop})
        return drop_field, def_drop

    if table_name == 'fixtures_add':
        if current_user.status_user == 'root':
            division = div_mod.Division.query.all()
        else:
            division = div_mod.Division.query.filter_by(access_status=current_user.access_user).all()

        for item in division:
            drop = ({item.id: item.division})
            drop_field.append({'id_div_fixtures': drop})

        test_reason = fixt_mod.STDTestReason.query.all()
        for item in test_reason:
            drop = ({item.id: item.reason})
            drop_field.append({'test_reason': drop})

        form_act = fixt_mod.STDFormAct.query.order_by(fixt_mod.STDFormAct.name_form.asc()).all()
        for item in form_act:
            drop = ({item.id: item.name_form})
            drop_field.append({'form_act': drop})

        yes_no = fixt_mod.STDYesNo.query.all()
        for item in yes_no:
            drop = ({item.id: item.yes_no})
            drop_field.append({'inspection': drop})
            drop_field.append({'static_test': drop})
            drop_field.append({'dynamic_test': drop})

        result_test = fixt_mod.STDResultTest.query.all()
        for item in result_test:
            drop = ({item.id: item.result_test})
            drop_field.append({'result_test': drop})

        if id_edit:
            item = div_mod.Division.query.filter_by(id=int(id_edit)).first()
            def_div = item.division
        else:
            def_div = ''
        def_reason = fixt_mod.STDTestReason.query.filter_by(reason='периодическое').first()
        def_drop = ({'id_div_fixtures': def_div, 'test_reason': def_reason.reason})
        return drop_field, def_drop

    if table_name == 'fixtures_edit':
        if current_user.status_user == 'root':
            division = div_mod.Division.query.all()
        else:
            division = div_mod.Division.query.filter_by(access_status=current_user.access_user).all()

        for item in division:
            drop = ({item.id: item.division})
            drop_field.append({'id_div_fixtures': drop})

        test_reason = fixt_mod.STDTestReason.query.all()
        for item in test_reason:
            drop = ({item.id: item.reason})
            drop_field.append({'test_reason': drop})

        form_act = fixt_mod.STDFormAct.query.order_by(fixt_mod.STDFormAct.name_form.asc()).all()
        for item in form_act:
            drop = ({item.id: item.name_form})
            drop_field.append({'form_act': drop})

        yes_no = fixt_mod.STDYesNo.query.all()
        for item in yes_no:
            drop = ({item.id: item.yes_no})
            drop_field.append({'inspection': drop})
            drop_field.append({'static_test': drop})
            drop_field.append({'dynamic_test': drop})

        result_test = fixt_mod.STDResultTest.query.all()
        for item in result_test:
            drop = ({item.id: item.result_test})
            drop_field.append({'result_test': drop})

        if id_edit:
            select_fixt = fixt_mod.Fixtures.query.filter_by(id=int(id_edit)).first()
            item = div_mod.Division.query.filter_by(id=int(select_fixt.id_div_fixtures)).first()
            def_div = item.division
        else:
            def_div = ''
        def_reason = fixt_mod.STDTestReason.query.filter_by(reason='периодическое').first()
        def_drop = ({'id_div_fixtures': def_div, 'test_reason': def_reason.reason})
        return drop_field, def_drop

    if table_name == 'Working_add':
        id_def_div = None
        id_def_pos = None
        main_position = div_mod.STDPosType.query.filter_by(pos_type='Основная').first()

        if current_user.status_user == 'root':
            division_list = div_mod.Division.query. \
                order_by(div_mod.Division.division.asc()).all()
        else:
            division_list = div_mod.Division.query.filter_by(access_status=current_user.access_user). \
                order_by(div_mod.Division.division.asc()).all()

        position_list = div_log.ActionAllPosition.get_position_in_div(type_position=main_position.pos_type)

        drop = ({None: ''})
        drop_field.append({'id_financially_responsible_division': drop})
        for item in division_list:
            drop = ({item.id: item.division})
            drop_field.append({'id_division': drop})
            drop_field.append({'id_financially_responsible_division': drop})
        if position_list:
            for item in position_list:
                drop = ({item.id: item.position})
                drop_field.append({'id_position': drop})

        drop_field = add_electric(drop_field)
        drop_field = add_rating(drop_field)
        drop_field = add_group_siz(drop_field)
        drop_field = add_gender('id_gender_working', drop_field)
        drop_field = add_clothes(drop_field)
        drop_field = add_footwear(drop_field)
        drop_field = add_head_size(drop_field)
        drop_field = add_gas_mask(drop_field)
        drop_field = add_mask(drop_field)
        drop_field = add_mittens(drop_field)
        drop_field = add_gloves(drop_field)

        return drop_field, def_drop, id_def_div, id_def_pos

    if table_name == 'WorkingPosition':
        drop_field = []
        exam_commission = work_mod.STDTypeExamCommission.query.all()
        for item in exam_commission:
            drop = ({item.id: item.type_commission})
            drop_field.append({'id_type_commission': drop})
        return drop_field

    if table_name == 'Working_edit':
        def_pos = None
        def_div = None
        position_list = None
        main_position = div_mod.STDPosType.query.filter_by(pos_type='Основная').first()
        working = work_mod.Working.query.filter_by(id=id_edit).first()
        main_position_working = work_mod.WorkingPosition.query. \
            join(div_mod.AllPosition, div_mod.AllPosition.id_position_type == main_position.id). \
            filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                        work_mod.WorkingPosition.id_working == working.id)). \
            first()
        if current_user.status_user == 'root':
            division_list = div_mod.Division.query. \
                order_by(div_mod.Division.division.asc()).all()
        else:
            division_list = div_mod.Division.query.filter_by(access_status=current_user.access_user). \
                order_by(div_mod.Division.division.asc()).all()

        if div_mod.Division.query.filter_by(id=working.id_division).first():
            def_div = div_mod.Division.query.filter_by(id=working.id_division).first()
        if def_div:
            if div_mod.AllPosition.query. \
                    join(div_mod.DivPosition, div_mod.DivPosition.id_division == def_div.id). \
                    filter(div_mod.AllPosition.id == div_mod.DivPosition.id_position). \
                    all():
                position_list = div_mod.AllPosition.query. \
                    order_by(div_mod.AllPosition.position.asc()). \
                    join(div_mod.DivPosition, div_mod.DivPosition.id_division == def_div.id). \
                    filter(and_(div_mod.AllPosition.id == div_mod.DivPosition.id_position,
                                div_mod.AllPosition.id_position_type == main_position.id)). \
                    order_by(div_mod.AllPosition.position.asc()). \
                    all()
        if main_position_working:
            def_pos = div_mod.AllPosition.query.filter_by(id=main_position_working.id_all_position).first()

        drop = ({None: ''})
        drop_field.append({'id_financially_responsible_division': drop})
        for item in division_list:
            drop = ({item.id: item.division})
            drop_field.append({'id_division': drop})
            drop_field.append({'id_financially_responsible_division': drop})
        if position_list:
            for item in position_list:
                drop = ({item.id: item.position})
                drop_field.append({'id_position': drop})

        def_drop = ({'id_division': def_div.division if def_div else def_div,
                     'id_position': def_pos.position if def_pos else def_pos})
        id_def_div = def_div.id if def_div else def_div
        id_def_pos = def_pos.id if def_pos else def_pos
        drop_field = add_electric(drop_field)
        drop_field = add_rating(drop_field)
        drop_field = add_group_siz(drop_field)
        drop_field = add_gender('id_gender_working', drop_field)
        drop_field = add_clothes(drop_field)
        drop_field = add_footwear(drop_field)
        drop_field = add_head_size(drop_field)
        drop_field = add_gas_mask(drop_field)
        drop_field = add_mask(drop_field)
        drop_field = add_mittens(drop_field)
        drop_field = add_gloves(drop_field)
        return drop_field, def_drop, id_def_div, id_def_pos

    if table_name == 'SlavePosition':
        if id_edit:
            main_position = div_mod.STDPosType.query.filter_by(pos_type='Основная').first()
            drop_field = []
            div_position = div_mod.DivPosition.query.filter_by(id_division=id_edit).all()
            for item in div_position:
                position = div_mod.AllPosition.query. \
                    filter(and_(div_mod.AllPosition.id == item.id_position,
                                div_mod.AllPosition.id_position_type == main_position.id)).first()
                if position:
                    drop_field.append({position.id: position.position})
            return drop_field
        return None


def generate_check_list(table_name=None, id_master=None):
    check_list = []
    access = current_user.access_user

    if table_name == 'combine_position_working':
        pass
        if id_master:
            combine_position_working = work_mod.WorkingPosition.query.filter_by(id_working=id_master).all()
            select_working = work_mod.Working.query.filter_by(id=id_master).first()
            select_type_pos = div_mod.STDPosType.query.filter_by(pos_type='Совмещение').first()
            all_combine_position = div_mod.AllPosition.query. \
                order_by(div_mod.AllPosition.position.asc()). \
                join(div_mod.DivPosition, div_mod.DivPosition.id_division == select_working.id_division).\
                filter(and_(div_mod.AllPosition.access_status == current_user.access_user,
                            div_mod.AllPosition.id_position_type == select_type_pos.id,
                            div_mod.AllPosition.id == div_mod.DivPosition.id_position)).all()
            for item in all_combine_position:
                boo = False
                for checked in combine_position_working:
                    if checked.id_all_position == item.id:
                        drop = ({'true': item.position})
                        check_list.append({item.id: drop})
                        boo = True
                if not boo:
                    drop = ({'false': item.position})
                    check_list.append({item.id: drop})
        return check_list

    if table_name == 'inst_wpd_in_prog':
        if id_master:
            inst_wpd_in_prog = prog_mod.InstructionInProgramme.query.filter_by(id_programme=id_master).all()
            programme = prog_mod.ProgrammeLearning.query.filter_by(id=id_master).first()
            all_inst_wpd = inst_mod.InstructionWPD.query.order_by(inst_mod.InstructionWPD.index_instruction.asc()).all()
            if programme:
                for item in all_inst_wpd:
                    boo = False
                    for checked in inst_wpd_in_prog:
                        if checked.id_instruction == item.id:
                            drop = ({'true': '(' + item.index_instruction + ') ' +
                                             item.name_instruction})
                            check_list.append({item.id: drop})
                            boo = True
                    if not boo:
                        drop = ({'false': '(' + item.index_instruction + ') ' +
                                          item.name_instruction})
                        check_list.append({item.id: drop})
        return check_list

    if table_name == 'ThemeInProgramme':
        select_list = prog_mod.ThemeInProgramme.query.filter_by(id_programme_learning=id_master).all()
        all_theme = inst_mod.STDThemeInstWPD.query. \
            order_by(inst_mod.STDThemeInstWPD.theme_instruction.asc()). \
            all()
        for item in all_theme:
            theme_show = item.theme_instruction
            boo = False
            for checked in select_list:
                if checked.id_std_theme_inst_wpd == item.id:
                    drop = ({'true': theme_show})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': theme_show})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'event_for_div':
        select_list = risk_mod.EventForDivPos.query.filter_by(id_event=id_master).all()
        select_type_pos = div_mod.STDPosType.query.filter_by(pos_type='Основная').first()
        all_div_position = div_mod.DivPosition.query. \
            join(div_mod.AllPosition,
                 div_mod.AllPosition.access_status == current_user.access_user). \
            filter(div_mod.AllPosition.id_position_type == select_type_pos.id). \
            order_by(div_mod.AllPosition.position.asc()). \
            filter(div_mod.DivPosition.id_position == div_mod.AllPosition.id).all()
        for item in all_div_position:
            item_div = div_mod.Division.query.filter_by(id=item.id_division).first()
            item_pos = div_mod.AllPosition.query.filter_by(id=item.id_position).first()
            position_show = item_pos.position + ' (' + item_div.division + ')'
            boo = False
            for checked in select_list:
                if checked.id_div_position == item.id:
                    drop = ({'true': position_show})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': position_show})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'inst_for_div':
        select_list = prog_mod.InstructionForDivPos.query.filter_by(id_instruction=id_master).all()
        meaning = div_mod.STDMeaningPos.query.filter_by(meaning='Рабочий').first()
        all_div_position = div_mod.DivPosition.query. \
            join(div_mod.AllPosition,
                 div_mod.AllPosition.access_status == current_user.access_user). \
            filter(div_mod.AllPosition.id_meaning_pos == meaning.id). \
            order_by(div_mod.AllPosition.position.asc()). \
            filter(div_mod.DivPosition.id_position == div_mod.AllPosition.id).all()
        for item in all_div_position:
            item_div = div_mod.Division.query.filter_by(id=item.id_division).first()
            item_pos = div_mod.AllPosition.query.filter_by(id=item.id_position).first()
            position_show = item_pos.position + ' (' + item_div.division + ')'
            boo = False
            for checked in select_list:
                if checked.id_div_position == item.id:
                    drop = ({'true': position_show})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': position_show})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'ListPositionInProgramme':
        select_list = prog_mod.ListPositionInProgramme.query.filter_by(id_programme_learning=id_master).all()
        type_programme = prog_mod.STDKindProgramme.query. \
            join(prog_mod.ProgrammeLearning, prog_mod.ProgrammeLearning.id == id_master). \
            filter(prog_mod.ProgrammeLearning.id_kind_programme == prog_mod.STDKindProgramme.id).first()
        meaning = div_mod.STDMeaningPos.query.filter_by(meaning='Рабочий').first()
        if div_mod.STDPosType.query.filter_by(pos_type=type_programme.kind_programme).first():
            type_position = div_mod.STDPosType.query.filter_by(pos_type=type_programme.kind_programme).first()
            all_div_position = div_mod.DivPosition.query. \
                join(div_mod.AllPosition,
                     div_mod.AllPosition.access_status == current_user.access_user). \
                order_by(div_mod.AllPosition.position.asc()). \
                filter(and_(div_mod.AllPosition.id_meaning_pos == meaning.id,
                            div_mod.AllPosition.id_position_type == type_position.id)). \
                filter(div_mod.DivPosition.id_position == div_mod.AllPosition.id).all()
        else:
            all_div_position = div_mod.DivPosition.query. \
                join(div_mod.AllPosition,
                     div_mod.AllPosition.access_status == current_user.access_user). \
                order_by(div_mod.AllPosition.position.asc()). \
                filter(div_mod.AllPosition.id_meaning_pos == meaning.id). \
                filter(div_mod.DivPosition.id_position == div_mod.AllPosition.id).all()
        for item in all_div_position:
            item_div = div_mod.Division.query.filter_by(id=item.id_division).first()
            item_pos = div_mod.AllPosition.query.filter_by(id=item.id_position).first()
            position_show = item_pos.position + ' (' + item_div.division + ')'
            boo = False
            for checked in select_list:
                if checked.id_div_position == item.id:
                    drop = ({'true': position_show})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': position_show})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'MemberCommissionOrder':
        if id_master:
            member_commission = ad_order_mod.MemberCommissionOrder.query.filter_by(
                id_enumeration_work=id_master).all()
            enumeration_work = ad_order_mod.STDEnumerationWork.query.filter_by(id=id_master).first()
            meaning = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
            all_working = work_mod.Working.query. \
                order_by(work_mod.Working.fio.asc()). \
                join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning.id). \
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
                filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()
            if enumeration_work:
                for item in all_working:
                    def_pos = work_log.ActionWorking.get_position_working(item, 'Основная')
                    boo = False
                    for checked in member_commission:
                        if checked.id_member == item.id:
                            drop = ({'true': item.fio + ' (' + def_pos.position + ')'})
                            check_list.append({item.id: drop})
                            boo = True
                    if not boo:
                        drop = ({'false': item.fio + ' (' + def_pos.position +')'})
                        check_list.append({item.id: drop})
        return check_list

    if table_name == 'MemberCommissionProgramme':
        if id_master:
            member_commission = prog_mod.MemberCommissionProgramme.query.filter_by(
                id_programme_learning=id_master).all()
            programme = prog_mod.ProgrammeLearning.query.filter_by(id=id_master).first()
            meaning = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
            all_working = work_mod.Working.query. \
                order_by(work_mod.Working.fio.asc()). \
                join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning.id). \
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
                filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()
            if programme:
                for item in all_working:
                    def_pos = work_log.ActionWorking.get_position_working(item, 'Основная')
                    boo = False
                    for checked in member_commission:
                        if checked.id_member == item.id:
                            drop = ({'true': item.fio + ' (' + def_pos.position + ')'})
                            check_list.append({item.id: drop})
                            boo = True
                    if not boo:
                        drop = ({'false': item.fio + ' (' + def_pos.position + ')'})
                        check_list.append({item.id: drop})
        return check_list

    if table_name == 'MemberCommissionRisk':
        member_commission = risk_mod.MemberCommissionRisk.query.filter_by(
            access_status=current_user.access_user).all()
        meaning = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
        all_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning.id). \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()
        for item in all_working:
            def_pos = work_log.ActionWorking.get_position_working(item, 'Основная')
            boo = False
            for checked in member_commission:
                if checked.id_member == item.id:
                    drop = ({'true': item.fio + ' (' + def_pos.position + ')'})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': item.fio + ' (' + def_pos.position + ')'})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'MemberCommissionFixture':
        check_list = []
        select_member = fixt_mod.MemberCommissionFixture.query.all()
        all_working = work_mod.Working.query. \
            filter(or_(div_mod.Division.access_status == access,
                       div_mod.Division.access_status == 'all')). \
            filter(work_mod.Working.id_division == div_mod.Division.id). \
            order_by(work_mod.Working.fio.asc()).all()
        for item in all_working:
            boo = False
            for checked in select_member:
                if checked.id_member == item.id:
                    drop = ({'true': item.fio})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': item.fio})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'EditMemberCommissionExaminationInner':
        check_list = []
        select_object = work_mod.STDTypeExamCommission.query.filter_by(type_commission='объект').first()
        select_member = exam_mod.EditMemberCommissionExamination.query.\
            filter_by(id_std_type_commission_exam=select_object.id).\
            all()
        meaning_pos = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
        all_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning_pos.id). \
            filter(or_(div_mod.AllPosition.access_status == current_user.access_user,
                       div_mod.AllPosition.access_status == 'all')). \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()
        for item in all_working:
            boo = False
            for checked in select_member:
                if checked.id_working == item.id:
                    drop = ({'true': item.fio})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': item.fio})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'EditMemberCommissionExaminationOuter':
        check_list = []
        select_object = work_mod.STDTypeExamCommission.query.filter_by(type_commission='филиал').first()
        select_member = exam_mod.EditMemberCommissionExamination.query.\
            filter_by(id_std_type_commission_exam=select_object.id).\
            all()
        meaning_pos = div_mod.STDMeaningPos.query.filter_by(meaning='ИТР').first()
        all_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning_pos.id). \
            filter(or_(div_mod.AllPosition.access_status == current_user.access_user,
                       div_mod.AllPosition.access_status == 'all')). \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
            filter(work_mod.Working.id == work_mod.WorkingPosition.id_working).all()
        for item in all_working:
            boo = False
            for checked in select_member:
                if checked.id_working == item.id:
                    drop = ({'true': item.fio})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': item.fio})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'div_subject':
        div_object = subj_mod.SubjectDiv.query.filter_by(id_subject=id_master).all()
        all_div = div_mod.Division.query.order_by(div_mod.Division.division.asc()).all()
        for item in all_div:
            boo = False
            for checked in div_object:
                if checked.id_division == item.id and current_user.access_user == item.access_status:
                    drop = ({'true': item.division})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo and current_user.access_user == item.access_status:
                drop = ({'false': item.division})
                check_list.append({item.id: drop})

        return check_list

    if table_name == 'position_course':
        pos_courses = train_mod.CoursesAllPosition.query.filter_by(id_training_courses=id_master).all()
        all_pos = div_mod.AllPosition.query.\
            join(div_mod.Division, div_mod.Division.access_status == access).\
            join(work_mod.Working, work_mod.Working.id_division == div_mod.Division.id).\
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == work_mod.Working.id).\
            filter(div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position).\
            order_by(div_mod.AllPosition.position.asc()).\
            all()
        for item in all_pos:
            boo = False
            for checked in pos_courses:
                if checked.id_all_position == item.id and current_user.access_user == item.access_status:
                    drop = ({'true': item.position})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo and current_user.access_user == item.access_status:
                drop = ({'false': item.position})
                check_list.append({item.id: drop})

        return check_list

    if table_name == 'MeasuresInFactory':
        if id_master:
            measures_in_factory = fac_mod.MeasuresInFactory.query.filter_by(id_manufacture_factory=id_master).all()
            all_measures = fac_mod.SafetyMeasures.query.order_by(fac_mod.SafetyMeasures.note_measures.asc()).all()
            if fac_mod.ManufactureFactory.query.filter_by(id=id_master).first():
                manufacture_factory = fac_mod.ManufactureFactory.query.filter_by(id=id_master).first()
                for item in all_measures:
                    theme_measures = fac_mod.STDThemeMeasures.query.get(item.id_theme_measures)
                    boo = False
                    for checked in measures_in_factory:
                        if checked.id_safety_measures == item.id:
                            drop = ({'true': item.note_measures + ' (' + theme_measures.theme_measures + ')'})
                            check_list.append({item.id: drop})
                            boo = True
                    if not boo:
                        drop = ({'false': item.note_measures + ' (' + theme_measures.theme_measures + ')'})
                        check_list.append({item.id: drop})
        return check_list

    if table_name == 'siz_in_group':
        if id_master:
            siz_in_group = siz_mod.SizInGroup.query.filter_by(id_group_siz=id_master).all()
            group = siz_mod.GroupSiz.query.filter_by(id=id_master).first()
            all_siz = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.siz_name.asc()).all()
            if group:
                for item in all_siz:
                    if item.id_gender_siz == group.id_gender or \
                            work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) == 'всем':
                        boo = False
                        for checked in siz_in_group:
                            if checked.id_siz == item.id:
                                drop = ({'true': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) +
                                                 ') ' + item.siz_name + ' (ОТТ: "' + item.ott + '")'})
                                check_list.append({item.id: drop})
                                boo = True
                        if not boo:
                            drop = ({'false': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) +
                                              ') ' + item.siz_name + ' (ОТТ: "' + item.ott + '")'})
                            check_list.append({item.id: drop})
        return check_list

    if table_name == 'group_siz_to_replace':
        group_siz_replace = siz_mod.GroupSizToReplace.query.all()
        all_siz = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.siz_name.asc()).all()
        for item in all_siz:
            boo = False
            for checked in group_siz_replace:
                if checked.id_siz == item.id:
                    drop = ({'true': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) +
                                     ') ' + item.siz_name + ' (ОТТ: "' + item.ott + '")'})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) +
                                  ') ' + item.siz_name + ' (ОТТ: "' + item.ott + '")'})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'replacement_siz':
        siz_replace = siz_mod.ReplacementSiz.query.filter_by(id_group_siz_replace=id_master).all()
        all_siz = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.siz_name.asc()).all()
        for item in all_siz:
            boo = False
            for checked in siz_replace:
                if checked.id_siz == item.id:
                    drop = ({'true': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) +
                                     ') ' + item.siz_name + ' (ОТТ: "' + item.ott + '")'})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) +
                                  ') ' + item.siz_name + ' (ОТТ: "' + item.ott + '")'})
                check_list.append({item.id: drop})
        return check_list

    if table_name == 'isolate':
        isolate_select = iso_mod.Isolate.query.all()
        list_iso = []
        counts = 0
        now_date = datetime.date.today()
        txt = ''
        for item in isolate_select:
            list_iso.append([])
            list_iso[counts].append(item.id)
            date_txt_test = False
            date_txt_inspection = False
            txt = ''
            date_txt = now_date

            if item.test_date:
                print(item.test_date, now_date.month - item.test_date.month)
                date_txt_test = add_months(item.test_date, item.test_period) - datetime.timedelta(days=1)
                if (now_date.month - item.test_date.month) <= (item.test_period - 5):

                # list_iso[counts].append(add_months(item.test_date, item.test_period) - datetime.timedelta(days=1))
                    txt += '-испытание'

            if item.inspection_date:
                date_txt_inspection = add_months(item.inspection_date, item.inspection_period) - datetime.timedelta(days=1)
                if (now_date.month - item.inspection_date.month) <= (item.inspection_period - 2):
                    txt += '-осмотр'
            if date_txt_test and date_txt_inspection:
                if date_txt_test < date_txt_inspection:
                    date_txt = date_txt_test
                else:
                    date_txt = date_txt_inspection
            else:
                if date_txt_test:
                    date_txt = date_txt_test
                else:
                    date_txt = date_txt_inspection

            list_iso[counts].append(date_txt)
            list_iso[counts].append(item.inventory_number)
            list_iso[counts].append(item.name_isolate)
            counts += 1

        list_iso.sort(key=lambda name_isolate: name_isolate[3])
        list_iso.sort(key=lambda inventory_number: inventory_number[2])
        list_iso.sort(key=lambda date_test: date_test[1])
        for item in list_iso:
            if item[1]:
                test_date = item[1].strftime("%d.%m.%Y")
            else:
                test_date = 'None'
            drop = ({'false': str(test_date) + txt + ' (' + str(item[2]) + ')' + item[3]})
            check_list.append({item[0]: drop})
        return check_list

    if table_name == 'fixtures':
        fixtures_select = fixt_mod.Fixtures.query.all()
        list_fixt = []
        counts = 0
        for item in fixtures_select:
            list_fixt.append([])
            list_fixt[counts].append(item.id)
            if item.test_date:
                list_fixt[counts].append(add_months(item.test_date, item.periodicity_test) - datetime.timedelta(days=1))
            else:
                now_date = datetime.date.today()
                list_fixt[counts].append(now_date)
            list_fixt[counts].append(item.inventory_number)
            list_fixt[counts].append(item.fixtures)
            counts += 1

        list_fixt.sort(key=lambda fixtures: fixtures[3])
        list_fixt.sort(key=lambda inventory_number: inventory_number[2])
        list_fixt.sort(key=lambda date_test: date_test[1])

        for item in list_fixt:
            if item[1]:
                test_date = item[1].strftime("%d.%m.%Y")
            else:
                test_date = 'None'
            drop = ({'false': test_date + '(' + item[2] + ')' + item[3]})
            check_list.append({item[0]: drop})
        return check_list

    if table_name == 'JournalInstructionPWD':
        select_type_inst = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='Внешние').first()
        select_instruction = inst_mod.InstructionWPD.query. \
            order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
            join(prog_mod.ProgrammeLearning, prog_mod.ProgrammeLearning.access_status == current_user.access_user).\
            join(prog_mod.InstructionInProgramme,
                 prog_mod.InstructionInProgramme.id_programme == prog_mod.ProgrammeLearning.id).\
            filter(and_(inst_mod.InstructionWPD.id_type_instruction != select_type_inst.id,
                        inst_mod.InstructionWPD.id == prog_mod.InstructionInProgramme.id_instruction)). \
            distinct(inst_mod.InstructionWPD.index_instruction). \
            all()
        list_inst = []
        counts = 0
        for item in select_instruction:
            # select_instruction_journal = inst_mod.JournalInstructionPWD.query. \
            #     filter(and_(inst_mod.JournalInstructionPWD.date_confirmation == item.date_confirmation,
            #                 inst_mod.JournalInstructionPWD.index_instruction == item.index_instruction)).\
            #     first()
            # if select_instruction_journal is None:
            list_inst.append([])
            list_inst[counts].append(item.id)
            if item.date_confirmation:
                list_inst[counts].append(item.date_confirmation)
            else:
                list_inst[counts].append(datetime.date(1900, 1, 1))
            list_inst[counts].append(item.index_instruction)
            list_inst[counts].append(item.name_instruction)
            counts += 1

        list_inst.sort(key=lambda name_instruction: name_instruction[3])
        list_inst.sort(key=lambda index_instruction: index_instruction[2])
        list_inst.sort(key=lambda date_confirmation: date_confirmation[1])

        for item in list_inst:
            if item[1]:
                date_conf = item[1].strftime("%d.%m.%Y")
            else:
                date_conf = 'None'
            drop = ({'false': date_conf + '(' + item[2] + ')' + item[3]})
            check_list.append({item[0]: drop})
        return check_list

    if table_name == 'pos_working':
        div_pos_working = div_mod.DivPosition.query.filter_by(id_division=id_master)
        all_position = div_mod.AllPosition.query. \
            filter_by(access_status=current_user.access_user). \
            order_by(div_mod.AllPosition.position.asc()).all()
        for item in all_position:
            boo = False
            if div_mod.STDPosType.query.filter_by(id=item.id_position_type).first():
                pos_type = div_mod.STDPosType.query.filter_by(id=item.id_position_type).first()
                show_pos_type = pos_type.pos_type
            else:
                show_pos_type = 'Не назначено'
            for checked in div_pos_working:
                if checked.id_position == item.id:
                    drop = ({'true': item.position + ' (' + show_pos_type + ')'})
                    check_list.append({item.id: drop})
                    boo = True
            if not boo:
                drop = ({'false': item.position + ' (' + show_pos_type + ')'})
                check_list.append({item.id: drop})
        return check_list
    return False


def add_meaning_pos(drop_field):
    all_meaning_pos = div_mod.STDMeaningPos.query.all()
    for item in all_meaning_pos:
        drop = ({item.id: item.meaning})
        drop_field.append({'id_meaning_pos': drop})

    return drop_field


def add_electric(drop_field):
    electric = work_mod.STDElectric.query.all()
    for item in electric:
        drop = ({item.id: item.electric})
        drop_field.append({'id_electric': drop})

    return drop_field


def add_rating(drop_field):
    rating = work_mod.STDRating.query.all()
    for item in rating:
        drop = ({item.id: item.rating})
        drop_field.append({'id_rating': drop})

    return drop_field


def add_group_siz(drop_field):
    group_siz = siz_mod.GroupSiz.query.order_by(siz_mod.GroupSiz.name_group_siz.asc()).all()
    for item in group_siz:
        drop = ({item.id: work_log.ActionSTDGender.get_gender(id_item=item.id_gender) + ' - ' + item.name_group_siz})
        drop_field.append({'id_siz_group_working': drop})

    return drop_field


def add_gender(field, drop_field):
    gender = work_mod.STDGender.query.all()
    for item in gender:
        drop = ({item.id: item.gender})
        if field == 'id_gender_siz':
            drop_field.append({'id_gender_siz': drop})
        if field == 'id_gender_working' and item.gender != 'всем':
            drop_field.append({'id_gender_working': drop})
        if field == 'id_gender' and item.gender != 'всем':
            drop_field.append({'id_gender': drop})
    return drop_field


def add_clothes(drop_field):
    clothes = work_mod.STDClothes.query.order_by(work_mod.STDClothes.size_clothes.asc()).all()
    for item in clothes:
        drop = ({item.id: item.size_clothes})
        drop_field.append({'id_winter_clothes': drop})
        drop_field.append({'id_summer_clothes': drop})

    return drop_field


def add_footwear(drop_field):
    footwear = work_mod.STDFootwear.query.all()
    for item in footwear:
        drop = ({item.id: item.size_footwear})
        drop_field.append({'id_winter_footwear': drop})
        drop_field.append({'id_summer_footwear': drop})

    return drop_field


def add_head_size(drop_field):
    head = work_mod.STDHead.query.all()
    for item in head:
        drop = ({item.id: item.size_head})
        drop_field.append({'id_head_size': drop})

    return drop_field


def add_gas_mask(drop_field):
    gas_mask = work_mod.STDGasMask.query.all()
    for item in gas_mask:
        drop = ({item.id: item.size_gas_mask})
        drop_field.append({'id_gas_mask_size': drop})

    return drop_field


def add_mask(drop_field):
    mask = work_mod.STDMask.query.all()
    for item in mask:
        drop = ({item.id: item.size_mask})
        drop_field.append({'id_mask_size': drop})

    return drop_field


def add_mittens(drop_field):
    mittens = work_mod.STDMittens.query.all()
    for item in mittens:
        drop = ({item.id: item.size_mittens})
        drop_field.append({'id_mittens': drop})

    return drop_field


def add_gloves(drop_field):
    gloves = work_mod.STDGloves.query.all()
    for item in gloves:
        drop = ({item.id: item.size_gloves})
        drop_field.append({'id_gloves': drop})

    return drop_field


def add_type(drop_field):
    types = siz_mod.STDType.query.all()
    for item in types:
        drop = ({item.id: item.type})
        drop_field.append({'id_type': drop})

    return drop_field


def add_season(drop_field):
    season = siz_mod.STDSeason.query.all()
    for item in season:
        drop = ({item.id: item.season})
        drop_field.append({'id_season': drop})

    return drop_field


def add_type_size(drop_field):
    type_size = siz_mod.STDTypeSize.query.all()
    for item in type_size:
        drop = ({item.id: item.type_size})
        drop_field.append({'id_type_size': drop})

    return drop_field
