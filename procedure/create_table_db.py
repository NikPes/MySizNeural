from datetime import datetime

import logic_models.working_logic as work_log
import models.working_models as work_mod
import models.neural_models as neural_mod
import logic_models.neural_logic as neural_log
import models.division_models as div_mod
import logic_models.division_logic as div_log
import logic_models.user_logic as user_log
import models.user_models as user_mod
import logic_models.group_siz_logic as group_siz_log
import models.group_siz_models as group_siz_mod
import models.working_stack_models as stack_mod
import logic_models.working_stack_logic as stack_log
import models.fixtures_models as fixt_mod
import logic_models.fixtures_logic as fixt_log
import models.isolate_models as iso_mod
import logic_models.isolate_logic as iso_log
import models.instruction_models as inst_mod
import logic_models.instruction_logic as inst_log
import models.programme_learning_models as prog_mod
import logic_models.programme_logic as prog_log
import models.admission_order_models as ad_order_mod
import logic_models.admission_order_logic as ad_order_log
import models.manufacture_factory_models as fac_mod
import logic_models.manufacture_factory_logic as fac_log
import models.company_contractor_models as com_mod
import logic_models.company_contractor_logic as com_log
import models.examination_working_model as exam_mod
import logic_models.examination_working_logic as exam_log
import models.risks_model as risk_mod
import logic_models.risks_logic as risk_log


def fill_division():
    if not div_mod.STDMeaningPos.query.first():
        meaning_pos = div_mod.STDMeaningPos(meaning='Рабочий')
        div_log.ActionSTDMeaningPos.edit_records(meaning_pos)
        meaning_pos = div_mod.STDMeaningPos(meaning='ИТР')
        div_log.ActionSTDMeaningPos.edit_records(meaning_pos)

    if not div_mod.STDPosType.query.first():
        pos_type = div_mod.STDPosType(pos_type='Основная')
        div_log.ActionSTDPosType.new_records(pos_type)
        pos_type = div_mod.STDPosType(pos_type='Совмещение')
        div_log.ActionSTDPosType.new_records(pos_type)


def fill_std_section_company():
    if not com_mod.STDFunctional.query.first():
        functional = com_mod.STDFunctional(functional='исполнитель')
        com_log.ActionSTDFunctional.new_records(functional)
        functional = com_mod.STDFunctional(functional='страхующий')
        com_log.ActionSTDFunctional.new_records(functional)
        functional = com_mod.STDFunctional(functional='лицо ответственное за проведение анализа ГВС, страхующий')
        com_log.ActionSTDFunctional.new_records(functional)


def fill_std_section_measures():
    if not fac_mod.STDSectionInMeasures.query.first():
        section = fac_mod.STDSectionInMeasures(name_section='Начало')
        fac_log.ActionSTDSectionInMeasures.new_records(section)
        section = fac_mod.STDSectionInMeasures(name_section='Середина')
        fac_log.ActionSTDSectionInMeasures.new_records(section)
        section = fac_mod.STDSectionInMeasures(name_section='Окончание')
        fac_log.ActionSTDSectionInMeasures.new_records(section)

    if not fac_mod.STDThemeMeasures.query.first():
        section = fac_mod.STDThemeMeasures(theme_measures='Меры при подготовке')
        fac_log.ActionSTDThemeMeasures.new_records(section)
        section = fac_mod.STDThemeMeasures(theme_measures='Меры при проведении')
        fac_log.ActionSTDThemeMeasures.new_records(section)
        section = fac_mod.STDThemeMeasures(theme_measures='При подготовке и проведении')
        fac_log.ActionSTDThemeMeasures.new_records(section)


def fill_std_type_order():
    if not ad_order_mod.STDTypeOrder.query.first():
        type_order = ad_order_mod.STDTypeOrder(name_type_order='Огневые')
        ad_order_log.ActionSTDTypeOrder.new_records(type_order)
        type_order = ad_order_mod.STDTypeOrder(name_type_order='Газоопасные')
        ad_order_log.ActionSTDTypeOrder.new_records(type_order)
        type_order = ad_order_mod.STDTypeOrder(name_type_order='Повышенной опасности')
        ad_order_log.ActionSTDTypeOrder.new_records(type_order)

    if not ad_order_mod.STDTypeAttachments.query.first():
        type_attach = ad_order_mod.STDTypeAttachments(type_attachments='Пустое')
        ad_order_log.ActionSTDTypeAttachments.new_records(type_attach)
        type_attach = ad_order_mod.STDTypeAttachments(type_attachments='.docx')
        ad_order_log.ActionSTDTypeAttachments.new_records(type_attach)
        type_attach = ad_order_mod.STDTypeAttachments(type_attachments='.jpg')
        ad_order_log.ActionSTDTypeAttachments.new_records(type_attach)

    if not ad_order_mod.STDRoleCommissionOrder.query.first():
        role = ad_order_mod.STDRoleCommissionOrder(std_role='Утверждает')
        ad_order_log.ActionSTDRoleCommissionOrder.new_records(role)
        role = ad_order_mod.STDRoleCommissionOrder(std_role='Выдает')
        ad_order_log.ActionSTDRoleCommissionOrder.new_records(role)
        role = ad_order_mod.STDRoleCommissionOrder(std_role='Согласование СОТ')
        ad_order_log.ActionSTDRoleCommissionOrder.new_records(role)
        role = ad_order_mod.STDRoleCommissionOrder(std_role='Согласование ОПО')
        ad_order_log.ActionSTDRoleCommissionOrder.new_records(role)
        role = ad_order_mod.STDRoleCommissionOrder(std_role='Согласование взаимодействующий цех')
        ad_order_log.ActionSTDRoleCommissionOrder.new_records(role)


def fill_working_stack():
    if not stack_mod.WorkingStack.query.first():
        date_file = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        process_key = stack_mod.WorkingStack(work_process_key='neural_in_use', work_process_status='False',
                                             process_date=date_file)
        stack_log.ActionWorkingStack.add_working_key(process_key)
        process_key = stack_mod.WorkingStack(work_process_key='neural_in_learn', work_process_status='False',
                                             process_date=date_file)
        stack_log.ActionWorkingStack.add_working_key(process_key)


def fill_instruction_wpd():
    if not inst_mod.STDTypeInstWPD.query.first():
        type_inst = inst_mod.STDTypeInstWPD(type_instruction_wpd='ИОТВ')
        inst_log.ActionSTDTypeInstWPD.add_std_type_prog(type_inst)
        type_inst = inst_mod.STDTypeInstWPD(type_instruction_wpd='ИОТП')
        inst_log.ActionSTDTypeInstWPD.add_std_type_prog(type_inst)
        type_inst = inst_mod.STDTypeInstWPD(type_instruction_wpd='Внешние')
        inst_log.ActionSTDTypeInstWPD.add_std_type_prog(type_inst)
    if not inst_mod.STDRoleListInstruction.query.first():
        role_list = inst_mod.STDRoleListInstruction(role_list_instruction='Согласует')
        inst_log.ActionSTDRoleListInstruction.add_std_role(role_list)
        role_list = inst_mod.STDRoleListInstruction(role_list_instruction='Утверждает')
        inst_log.ActionSTDRoleListInstruction.add_std_role(role_list)


def fill_programme_learning():
    if not prog_mod.STDKindProgramme.query.first():
        kind_prog = prog_mod.STDKindProgramme(kind_programme='Основная')
        prog_log.ActionSTDKindProgramme.add_std_kind_prog(kind_prog)
        kind_prog = prog_mod.STDKindProgramme(kind_programme='Совмещение')
        prog_log.ActionSTDKindProgramme.add_std_kind_prog(kind_prog)
        kind_prog = prog_mod.STDKindProgramme(kind_programme='Сторонние')
        prog_log.ActionSTDKindProgramme.add_std_kind_prog(kind_prog)

    if not prog_mod.STDTypeProgramme.query.first():
        type_prog = prog_mod.STDTypeProgramme(type_programme='Обучение')
        prog_log.ActionSTDTypeProgramme.add_std_type_prog(type_prog)
        type_prog = prog_mod.STDTypeProgramme(type_programme='Инструктаж')
        prog_log.ActionSTDTypeProgramme.add_std_type_prog(type_prog)

    if not prog_mod.STDRoleCommissionProgramme.query.first():
        std_role = prog_mod.STDRoleCommissionProgramme(name_role='Согласовант')
        prog_log.ActionSTDRoleCommissionProgramme.add_std_role_comm_prog(std_role)
        std_role = prog_mod.STDRoleCommissionProgramme(name_role='Утверждает')
        prog_log.ActionSTDRoleCommissionProgramme.add_std_role_comm_prog(std_role)
        std_role = prog_mod.STDRoleCommissionProgramme(name_role='Разработчик')
        prog_log.ActionSTDRoleCommissionProgramme.add_std_role_comm_prog(std_role)
        std_role = prog_mod.STDRoleCommissionProgramme(name_role='Доп. согласовант')
        prog_log.ActionSTDRoleCommissionProgramme.add_std_role_comm_prog(std_role)


def fill_std_isolate():
    if not iso_mod.STDResultIsolate.query.first():
        result_isolate = iso_mod.STDResultIsolate(result_isolate='Удовл.')
        iso_log.ActionSTDResultIsolate.add_result_isolate(result_isolate)
        result_isolate = iso_mod.STDResultIsolate(result_isolate='Неуд.')
        iso_log.ActionSTDResultIsolate.add_result_isolate(result_isolate)


def fill_std_fixtures():
    if not fixt_mod.STDTestReason.query.first():
        reason = fixt_mod.STDTestReason(reason='первичное')
        fixt_log.ActionSTDTestReason.add_std_reason(reason)
        reason = fixt_mod.STDTestReason(reason='периодическое')
        fixt_log.ActionSTDTestReason.add_std_reason(reason)
        reason = fixt_mod.STDTestReason(reason='внеочередное')
        fixt_log.ActionSTDTestReason.add_std_reason(reason)

    if not fixt_mod.STDFormAct.query.first():
        name_form = fixt_mod.STDFormAct(name_form='Стелаж')
        fixt_log.ActionFormAct.add_std_form(name_form)
        name_form = fixt_mod.STDFormAct(name_form='Лестница')
        fixt_log.ActionFormAct.add_std_form(name_form)
        name_form = fixt_mod.STDFormAct(name_form='Верстак')
        fixt_log.ActionFormAct.add_std_form(name_form)
        name_form = fixt_mod.STDFormAct(name_form='Монтерские когти')
        fixt_log.ActionFormAct.add_std_form(name_form)
        name_form = fixt_mod.STDFormAct(name_form='Бесконечный канат')
        fixt_log.ActionFormAct.add_std_form(name_form)
        name_form = fixt_mod.STDFormAct(name_form='Полка подвесная')
        fixt_log.ActionFormAct.add_std_form(name_form)
        name_form = fixt_mod.STDFormAct(name_form='Стеллаж деревянный')
        fixt_log.ActionFormAct.add_std_form(name_form)

    if not fixt_mod.STDRoleCommissionFixture.query.first():
        role = fixt_mod.STDRoleCommissionFixture(std_role='Председатель комиссии')
        fixt_log.ActionSTDRole.add_std_role(role)
        role = fixt_mod.STDRoleCommissionFixture(std_role='Член комиссии')
        fixt_log.ActionSTDRole.add_std_role(role)

    if not exam_mod.STDRoleCommissionExamination.query.first():
        role = exam_mod.STDRoleCommissionExamination(std_role='Председатель комиссии')
        exam_log.ActionSTDRole.add_std_role(role)
        role = exam_mod.STDRoleCommissionExamination(std_role='Член комиссии')
        exam_log.ActionSTDRole.add_std_role(role)

    if not fixt_mod.STDYesNo.query.first():
        yesno = fixt_mod.STDYesNo(yes_no='Да')
        fixt_log.ActionSTDYesNo.add_std_yes_no(yesno)
        yesno = fixt_mod.STDYesNo(yes_no='Нет')
        fixt_log.ActionSTDYesNo.add_std_yes_no(yesno)

    if not fixt_mod.STDResultTest.query.first():
        result_test = fixt_mod.STDResultTest(result_test='Пригоден к эксплуатации')
        fixt_log.ActionSTDResultTest.add_std_result(result_test)
        result_test = fixt_mod.STDResultTest(result_test='Пригодны к эксплуатации')
        fixt_log.ActionSTDResultTest.add_std_result(result_test)
        result_test = fixt_mod.STDResultTest(result_test='Пригодна к эксплуатации')
        fixt_log.ActionSTDResultTest.add_std_result(result_test)
        result_test = fixt_mod.STDResultTest(result_test='Эксплуатация запрещена')
        fixt_log.ActionSTDResultTest.add_std_result(result_test)


def fill_stdsize():
    if not work_mod.STDRoleListCommissionExam.query.first():
        role_list = work_mod.STDRoleListCommissionExam(role_list='Разработчик')
        work_log.ActionSTDRoleListCommissionExam.add_std_role(role_list)
        role_list = work_mod.STDRoleListCommissionExam(role_list='Утверждает')
        work_log.ActionSTDRoleListCommissionExam.add_std_role(role_list)
    if not work_mod.STDElectric.query.first():
        electric = work_mod.STDElectric(electric='2гр.')
        work_log.ActionSTDElectric.add_stdelectric(electric)
        electric = work_mod.STDElectric(electric='3гр.')
        work_log.ActionSTDElectric.add_stdelectric(electric)
        electric = work_mod.STDElectric(electric='4гр.')
        work_log.ActionSTDElectric.add_stdelectric(electric)
        electric = work_mod.STDElectric(electric='5гр.')
        work_log.ActionSTDElectric.add_stdelectric(electric)

    if not work_mod.STDRating.query.first():
        rating = work_mod.STDRating(rating='3р.')
        work_log.ActionSTDRating.add_stdrating(rating)
        rating = work_mod.STDRating(rating='4р.')
        work_log.ActionSTDRating.add_stdrating(rating)
        rating = work_mod.STDRating(rating='5р.')
        work_log.ActionSTDRating.add_stdrating(rating)
        rating = work_mod.STDRating(rating='6р.')
        work_log.ActionSTDRating.add_stdrating(rating)
        rating = work_mod.STDRating(rating='7р.')
        work_log.ActionSTDRating.add_stdrating(rating)

    if not work_mod.STDTypeExamCommission.query.first():
        commission = work_mod.STDTypeExamCommission(type_commission='объект')
        work_log.ActionSTDTypeExamCommission.add_type_exam_commission(commission)
        commission = work_mod.STDTypeExamCommission(type_commission='филиал')
        work_log.ActionSTDTypeExamCommission.add_type_exam_commission(commission)
        commission = work_mod.STDTypeExamCommission(type_commission='ост')
        work_log.ActionSTDTypeExamCommission.add_type_exam_commission(commission)
        commission = work_mod.STDTypeExamCommission(type_commission='объект+филиал')
        work_log.ActionSTDTypeExamCommission.add_type_exam_commission(commission)

    if not work_mod.STDGender.query.first():
        gender = work_mod.STDGender(gender='муж')
        work_log.ActionSTDGender.add_stdgender(gender)
        gender = work_mod.STDGender(gender='жен')
        work_log.ActionSTDGender.add_stdgender(gender)
        gender = work_mod.STDGender(gender='всем')
        work_log.ActionSTDGender.add_stdgender(gender)

    if not group_siz_mod.STDSeason.query.first():
        season = group_siz_mod.STDSeason(season='лето')
        group_siz_log.ActionSTDSeason.add_stdseason(season)
        season = group_siz_mod.STDSeason(season='зима')
        group_siz_log.ActionSTDSeason.add_stdseason(season)
        season = group_siz_mod.STDSeason(season='всесезон')
        group_siz_log.ActionSTDSeason.add_stdseason(season)

    if not group_siz_mod.STDTypeSize.query.first():
        type_size = group_siz_mod.STDTypeSize(type_size='нет')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='зимняя одежда')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='летняя одежда')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='зимняя обувь')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='летняя обувь')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='голова')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='противогаз')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='респиратор')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='перчатки')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)
        type_size = group_siz_mod.STDTypeSize(type_size='руковицы')
        group_siz_log.ActionSTDTypeSize.add_stdtype_size(type_size)

    if not group_siz_mod.STDType.query.first():
        types = group_siz_mod.STDType(type='комплект')
        group_siz_log.ActionSTDType.add_stdtype(types)
        types = group_siz_mod.STDType(type='пара')
        group_siz_log.ActionSTDType.add_stdtype(types)
        types = group_siz_mod.STDType(type='штук')
        group_siz_log.ActionSTDType.add_stdtype(types)

    # .................риски
    if not risk_mod.STDWeightingFactor.query.first():
        weight = risk_mod.STDWeightingFactor(weighting_factor=1)
        risk_log.ActionSTDWeightingFactor.add_std_weight(weight)
        weight = risk_mod.STDWeightingFactor(weighting_factor=2)
        risk_log.ActionSTDWeightingFactor.add_std_weight(weight)
        weight = risk_mod.STDWeightingFactor(weighting_factor=3)
        risk_log.ActionSTDWeightingFactor.add_std_weight(weight)
        weight = risk_mod.STDWeightingFactor(weighting_factor=4)
        risk_log.ActionSTDWeightingFactor.add_std_weight(weight)
        weight = risk_mod.STDWeightingFactor(weighting_factor=5)
        risk_log.ActionSTDWeightingFactor.add_std_weight(weight)

    if not risk_mod.STDLevelRisk.query.first():
        level_risks = risk_mod.STDLevelRisk(level_risk='Низкий')
        risk_log.ActionSTDLevelRisk.add_std_level_risks(level_risks)
        level_risks = risk_mod.STDLevelRisk(level_risk='Умеренный')
        risk_log.ActionSTDLevelRisk.add_std_level_risks(level_risks)
        level_risks = risk_mod.STDLevelRisk(level_risk='Высокий')
        risk_log.ActionSTDLevelRisk.add_std_level_risks(level_risks)

    if not risk_mod.STDRiskAcceptability.query.first():
        risk_acceptability = risk_mod.STDRiskAcceptability(risk_acceptability='Приемлемый')
        risk_log.ActionSTDRiskAcceptability.add_std_risk_acceptability(risk_acceptability)
        risk_acceptability = risk_mod.STDRiskAcceptability(risk_acceptability='Допустимый')
        risk_log.ActionSTDRiskAcceptability.add_std_risk_acceptability(risk_acceptability)
        risk_acceptability = risk_mod.STDRiskAcceptability(risk_acceptability='Неприемлемый')
        risk_log.ActionSTDRiskAcceptability.add_std_risk_acceptability(risk_acceptability)

    if not user_mod.STDStatusUser.query.first():
        status = user_mod.STDStatusUser(status_user='root')
        user_log.ActionSTDStatusUser.add_stdstatus_user(status)
        status = user_mod.STDStatusUser(status_user='admin')
        user_log.ActionSTDStatusUser.add_stdstatus_user(status)
        status = user_mod.STDStatusUser(status_user='user')
        user_log.ActionSTDStatusUser.add_stdstatus_user(status)

    if not work_mod.STDClothes.query.first():
        clothes = work_mod.STDClothes(size_clothes='158;164-88;92')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='158;164-96;100')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='158;164-104;108')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='158;164-112;116')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='164;170-88;92')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='164;170-96;100')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='164;170-104;108')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='164;170-112;116')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='164;170-120;124')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='170;176-88;92')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='170;176-96;100')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='170;176-104;108')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='170;176-112;116')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='170;176-120;124')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='182;188-88;92')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='182;188-96;100')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='182;188-104;108')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='182;188-112;116')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='182;188-120;124')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='194;200-96;100')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes='194;200-104;108')
        work_log.ActionSTDClothes.add_stdclothes(clothes)
        clothes = work_mod.STDClothes(size_clothes = '194;200-112;116')
        work_log.ActionSTDClothes.add_stdclothes(clothes)

    if not work_mod.STDFootwear.query.first():
        footwear = work_mod.STDFootwear(size_footwear='р.35')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.36')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.37')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.38')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.39')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.40')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.41')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.42')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.43')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.44')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.45')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.46')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)
        footwear = work_mod.STDFootwear(size_footwear='р.47')
        work_log.ActionSTDFootwear.add_stdfootwear(footwear)

    if not work_mod.STDHead.query.first():
        head = work_mod.STDHead(size_head='54-56')
        work_log.ActionSTDHead.add_stdhead(head)
        head = work_mod.STDHead(size_head='57-59')
        work_log.ActionSTDHead.add_stdhead(head)
        head = work_mod.STDHead(size_head='60-62')
        work_log.ActionSTDHead.add_stdhead(head)

    if not work_mod.STDGasMask.query.first():
        gas_mask = work_mod.STDGasMask(size_gas_mask='р.2')
        work_log.ActionSTDGasMask.add_stdgasMask(gas_mask)
        gas_mask = work_mod.STDGasMask(size_gas_mask='р.3')
        work_log.ActionSTDGasMask.add_stdgasMask(gas_mask)
        gas_mask = work_mod.STDGasMask(size_gas_mask='р.4')
        work_log.ActionSTDGasMask.add_stdgasMask(gas_mask)

    if not work_mod.STDMask.query.first():
        mask = work_mod.STDMask(size_mask='р.2')
        work_log.ActionSTDMask.add_stdmask(mask)
        mask = work_mod.STDMask(size_mask='р.3')
        work_log.ActionSTDMask.add_stdmask(mask)
        mask = work_mod.STDMask(size_mask='р.4')
        work_log.ActionSTDMask.add_stdmask(mask)

    if not work_mod.STDMittens.query.first():
        mittens = work_mod.STDMittens(size_mittens='р.8')
        work_log.ActionSTDMittens.add_stdmittens(mittens)
        mittens = work_mod.STDMittens(size_mittens='р.9')
        work_log.ActionSTDMittens.add_stdmittens(mittens)
        mittens = work_mod.STDMittens(size_mittens='р.10')
        work_log.ActionSTDMittens.add_stdmittens(mittens)
        mittens = work_mod.STDMittens(size_mittens='р.11')
        work_log.ActionSTDMittens.add_stdmittens(mittens)

    if not work_mod.STDGloves.query.first():
        gloves = work_mod.STDGloves(size_gloves='р.8')
        work_log.ActionSTDGloves.add_stdgloves(gloves)
        gloves = work_mod.STDGloves(size_gloves='р.9')
        work_log.ActionSTDGloves.add_stdgloves(gloves)
        gloves = work_mod.STDGloves(size_gloves='р.10')
        work_log.ActionSTDGloves.add_stdgloves(gloves)
        gloves = work_mod.STDGloves(size_gloves='р.11')
        work_log.ActionSTDGloves.add_stdgloves(gloves)
