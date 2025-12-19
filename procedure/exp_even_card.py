import datetime

import openpyxl as oxl
from flask_login import current_user
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side, PatternFill, Color
from sqlalchemy import and_

import models.subject_models as subj_mod
import logic_models.working_logic as work_log
import models.downloads_models as down_mod
import models.working_models as work_mod
import models.division_models as div_mod
import models.risks_model as risk_mod
from app import db
from config import basedir

position_abbreviations = {
    "Электромонтер по ремонту и обслуживанию электрооборудования": "Электромонтер по РиОЭО",
    "Слесарь по ремонту технологических установок": "Слесарь по РТУ",
    "Оператор нефтепродуктоперекачивающей станции": "Оператор НППС",
    "Аппаратчик очистки сточных вод": "Аппаратчик ОСВ",
    "Инженер по контрольно-измерительным приборам и автоматике": "Инженер КИПиА",
    "Уборщик производственных и служебных помещений": "Уборщик ПиСП",
    "Лаборант химического анализа": "Лаборант ХА",
    "Инженер-механик": "Инж.Мех.",
    "Ведущий инженер-электроник": "Вед.Инж.Эл.",
    "Заместитель": "Зам.",
    "Ведущий": "Вед.",
}

def get_abbreviated_position(position):
    # Ищем базовое название без категории
    for full_name, short_name in position_abbreviations.items():
        if full_name in position:
            # Сохраняем категорию если есть
            category = position.replace(full_name, "").strip()
            return f"{short_name} {category}" if category else short_name
    return position

def export_even_card():
    wb = oxl.Workbook()
    wb.properties.language = 'ru-RU'
    ws = wb.active
    xl_style = NamedStyle('MyStyle')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=11,
                         bold=False,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000',
                         charset=204)
    wb.add_named_style(xl_style)

    xl_style_border = NamedStyle('MyStyle_border')
    xl_style_border.font = Font(name='Franklin Gothic Book',
                         size=10,
                         bold=False,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style_border.border = Border(left=Side(style='thin'),
                             right=Side(style='thin'),
                             top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style_border)

    xl_style_bottom = NamedStyle('MyStyle_bottom')
    xl_style_bottom.font = Font(name='Franklin Gothic Book',
                         size=11,
                         bold=False,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style_bottom.border = Border(bottom=Side(style='thin'))
    wb.add_named_style(xl_style_bottom)

    fill_title = PatternFill(patternType='solid',
                             fill_type='solid',
                             fgColor=Color('87A5B3'))
    fill_other = PatternFill(patternType='solid',
                             fill_type='solid',
                             fgColor=Color('93A9B3'))

    # Выбираем основные профессии доступные пользователю с фильтрацией по назначено ли событие

    select_type_pos = div_mod.STDPosType.query.filter_by(pos_type='Основная').first()
    select_div_position = div_mod.DivPosition.query. \
        join(risk_mod.ThemeRisksList,
             risk_mod.ThemeRisksList.access_status == current_user.access_user). \
        join(risk_mod.RisksList,
             risk_mod.RisksList.id_theme_risks == risk_mod.ThemeRisksList.id). \
        join(risk_mod.RisksListEvent,
             risk_mod.RisksListEvent.id_risks_list == risk_mod.RisksList.id). \
        filter(div_mod.DivPosition.id == risk_mod.EventForDivPos.id_div_position).all()

    index_shell = 0
    for item_div_position in select_div_position:
        select_position = div_mod.AllPosition.query.get(item_div_position.id_position)
        select_division = div_mod.Division.query.get(item_div_position.id_division)
        select_event_div_pos = risk_mod.EventForDivPos.query.filter_by(id_div_position=item_div_position.id).all()

        select_subject = (subj_mod.Subject.query
                          .join(subj_mod.SubjectDiv,
                                subj_mod.SubjectDiv.id_division == select_division.id)
                          .filter(subj_mod.Subject.id == subj_mod.SubjectDiv.id_subject)
                          .first())

        name_profession = select_position.position + ' (' + select_division.division.replace(' ЛПДС "Кротовка"', '') + ')'
        name_sheet = get_abbreviated_position(select_position.position) + ' (' + select_division.division + ')'
        name_subject = select_subject.name_subject
        ws = create_title(wb, index_shell, name_profession, name_sheet, name_subject, fill_title)
        rows = 13
        temp_index_risk = None
        first_row = rows  # Запоминаем первую строку группы
        for item_event_div_pos in select_event_div_pos:
            select_event = (risk_mod.RisksListEvent.query
                            .join(risk_mod.RisksList,
                                  risk_mod.RisksList.id == risk_mod.RisksListEvent.id_risks_list)
                            .join(risk_mod.ThemeRisksList,
                                  risk_mod.ThemeRisksList.id == risk_mod.RisksList.id_theme_risks)
                            .filter(risk_mod.ThemeRisksList.access_status == current_user.access_user)
                            .filter(risk_mod.RisksListEvent.id == item_event_div_pos.id_event))

            select_event_sort = (select_event.order_by(risk_mod.ThemeRisksList.index_theme_risks_list.asc(),
                                 risk_mod.RisksList.index_risks_list.asc(),
                                 risk_mod.RisksListEvent.index_dangerous_event.asc())
                                 .all())

            for item_event_sort in select_event_sort:
                # Получаем связанные данные
                risks_list = risk_mod.RisksList.query.get(item_event_sort.id_risks_list)
                theme_risks_list = risk_mod.ThemeRisksList.query.get(risks_list.id_theme_risks)
                event_index = (f"{theme_risks_list.index_theme_risks_list}"
                               f"{risks_list.index_risks_list}"
                               f"{item_event_sort.index_dangerous_event}")
                if temp_index_risk != risks_list.index_risks_list:
                    if first_row != rows:
                        # Объединяем ячейки предыдущей группы, если она не пустая
                        ws.merge_cells(f'B{first_row}:B{rows - 1}')
                    # Начинаем новую группу
                    temp_index_risk = risks_list.index_risks_list
                    first_row = rows

                ws.cell(first_row, 2).style = 'MyStyle_border'
                ws.cell(first_row, 2).fill = fill_other
                ws.cell(first_row, 2).alignment = Alignment(horizontal='center', vertical='center',
                                                            wrap_text=True)
                ws.cell(first_row, 2).value = risks_list.name_risks_list

                ws.cell(rows, 1).style = 'MyStyle_border'
                ws.cell(rows, 1).fill = fill_other
                ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 1).value = event_index

                ws.cell(rows, 3).style = 'MyStyle_border'
                ws.cell(rows, 3).fill = fill_other
                ws.cell(rows, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 3).value = item_event_sort.name_dangerous_event

                ws.cell(rows, 4).style = 'MyStyle_border'
                ws.cell(rows, 4).fill = fill_other
                ws.cell(rows, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 4).value = item_event_sort.name_source_danger

                ws.cell(rows, 5).style = 'MyStyle_border'
                ws.cell(rows, 5).fill = fill_other
                ws.cell(rows, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 5).value = item_event_sort.consequences

                if risk_mod.STDWeightingFactor.query.get(item_event_sort.severity_damage):
                    select_severity_damage = risk_mod.STDWeightingFactor.query.get(item_event_sort.severity_damage)
                    show_severity_damage = select_severity_damage.weighting_factor
                else:
                    show_severity_damage = "0"
                ws.cell(rows, 6).style = 'MyStyle_border'
                ws.cell(rows, 6).fill = fill_other
                ws.cell(rows, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 6).value = show_severity_damage

                if risk_mod.STDWeightingFactor.query.get(item_event_sort.probability_occurrence):
                    select_probability_occurrence = (risk_mod.STDWeightingFactor.query.
                                                     get(item_event_sort.probability_occurrence))
                    show_probability_occurrence = select_probability_occurrence.weighting_factor
                else:
                    show_probability_occurrence = "0"
                ws.cell(rows, 7).style = 'MyStyle_border'
                ws.cell(rows, 7).fill = fill_other
                ws.cell(rows, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 7).value = show_probability_occurrence

                ws.cell(rows, 8).style = 'MyStyle_border'
                ws.cell(rows, 8).fill = fill_other
                ws.cell(rows, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 8).value = item_event_sort.value_risk_indicator

                if risk_mod.STDLevelRisk.query.get(item_event_sort.level_professional_risk):
                    select_level_professional_risk = (risk_mod.STDLevelRisk.query.
                                                     get(item_event_sort.level_professional_risk))
                    show_level_professional_risk = select_level_professional_risk.level_risk
                else:
                    show_level_professional_risk = "Низкий"
                ws.cell(rows, 9).style = 'MyStyle_border'
                ws.cell(rows, 9).fill = fill_other
                ws.cell(rows, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 9).value = show_level_professional_risk

                ws.cell(rows, 10).style = 'MyStyle_border'
                ws.cell(rows, 10).fill = fill_other
                ws.cell(rows, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 10).value = item_event_sort.existing_measures

                if risk_mod.STDRiskAcceptability.query.get(item_event_sort.risk_acceptability):
                    select_risk_acceptability = (risk_mod.STDRiskAcceptability.query.
                                                     get(item_event_sort.risk_acceptability))
                    show_risk_acceptability = select_risk_acceptability.risk_acceptability
                else:
                    show_risk_acceptability = "Приемлемый"
                ws.cell(rows, 11).style = 'MyStyle_border'
                ws.cell(rows, 11).fill = fill_other
                ws.cell(rows, 11).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(rows, 11).value = show_risk_acceptability

                rows += 1

        ws = print_bottom_info(ws, rows, item_div_position)

    date_file_to_base = str(datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S"))
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = 'Карты идентификации опасностей ' + current_user.login_user + ' ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Карты идентификации опасностей',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()

def print_bottom_info(ws, rows, item_div_position):
    rows += 4

    ws.merge_cells(f'A{rows}:C{rows}')
    ws.cell(rows, 1).style = 'MyStyle'
    ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows, 1).value = 'Карту составил: руководитель рабочей группы:'

    ws.cell(rows + 1, 5).style = 'MyStyle_bottom'
    ws.cell(rows + 1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 1, 5).value = ''

    ws.merge_cells(f'G{rows + 1}:H{rows + 1}')
    ws.cell(rows + 1, 7).style = 'MyStyle_bottom'
    ws.cell(rows + 1, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 1, 7).value = (work_log.ActionWorking.
                                  get_fio_responsible_division(division_id=item_div_position.id_division))

    ws.cell(rows + 2, 5).style = 'MyStyle'
    ws.cell(rows + 2, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 2, 5).font = Font(size=9)
    ws.cell(rows + 2, 5).value = '(подпись)'

    ws.merge_cells(f'G{rows + 2}:H{rows + 2}')
    ws.cell(rows + 2, 7).style = 'MyStyle'
    ws.cell(rows + 2, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 2, 7).font = Font(size=9)
    ws.cell(rows + 2, 7).value = 'И.О.Фамилия'

    ws.merge_cells(f'A{rows + 4}:C{rows + 4}')
    ws.cell(rows + 4, 1).style = 'MyStyle'
    ws.cell(rows + 4, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 4, 1).value = 'Ознакомлены: работники указанной в карте должности (профессии)'

    rows = rows + 6

    select_working = work_mod.Working.query. \
        join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == item_div_position.id_position). \
        filter(and_(work_mod.Working.id == work_mod.WorkingPosition.id_working,
                    work_mod.Working.id_division == item_div_position.id_division)).all()

    for item in select_working:
        get_position =  div_mod.AllPosition.query.filter_by(id=item_div_position.id_position).first()

        ws.merge_cells(f'A{rows}:C{rows}')
        ws.cell(rows, 1).style = 'MyStyle_bottom'
        ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 1).value = get_position.position

        ws.cell(rows, 5).style = 'MyStyle_bottom'
        ws.cell(rows, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 5).value = ''

        fio = item.fio.split()
        fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'

        ws.merge_cells(f'G{rows}:H{rows}')
        ws.cell(rows, 7).style = 'MyStyle_bottom'
        ws.cell(rows, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 7).value = fio_show

        rows += 1
        ws.merge_cells(f'A{rows}:C{rows}')
        ws.cell(rows, 1).style = 'MyStyle'
        ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 1).font = Font(size=9)
        ws.cell(rows, 1).value = 'Должность (профессия)'

        ws.cell(rows, 5).style = 'MyStyle'
        ws.cell(rows, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 5).font = Font(size=9)
        ws.cell(rows, 5).value = '(подпись)'

        ws.merge_cells(f'G{rows}:H{rows}')
        ws.cell(rows, 7).style = 'MyStyle'
        ws.cell(rows, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 7).font = Font(size=9)
        ws.cell(rows, 7).value = 'И.О.Фамилия'

        rows += 2



    return ws

def create_title(wb, index_shell, name_profession, name_sheet, name_subject, fill_title):
    ws = wb.create_sheet(name_sheet, 0)
    wb.active = index_shell
    index_shell += 1
    col_width = ['10', '21', '20', '20', '17', '15', '15', '15', '15', '64', '14']
    colwidth_num = 1
    for item in col_width:
        ws.column_dimensions[chr(colwidth_num + 64)].width = float(item)
        colwidth_num += 1

    ws.merge_cells('A1:K1')
    ws.cell(1, 1).style = 'MyStyle'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = 'Карта идентификации опасностей и оценки рисков'

    ws.merge_cells('A3:F3')
    ws.cell(3, 1).style = 'MyStyle'
    ws.cell(3, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(3, 1).value = 'ОСТ'

    ws.merge_cells('A4:F4')
    ws.cell(4, 1).style = 'MyStyle'
    ws.cell(4, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(4, 1).value = 'Филиал'

    ws.merge_cells('A5:F5')
    ws.cell(5, 1).style = 'MyStyle'
    ws.cell(5, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(5, 1).value = 'Структурное подразделение'

    ws.merge_cells('A6:F6')
    ws.cell(6, 1).style = 'MyStyle'
    ws.cell(6, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(6, 1).value = 'Наименование должности (профессии)'

    ws.merge_cells('A7:F7')
    ws.cell(7, 1).style = 'MyStyle'
    ws.cell(7, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(7, 1).value = 'Дата проведения идентификации опасностей и оценки рисков'

    ws.merge_cells('G3:K3')
    ws.cell(3, 7).style = 'MyStyle_bottom'
    ws.cell(3, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 7).value = 'АО "Транснефть - Приволга"'

    ws.merge_cells('G4:K4')
    ws.cell(4, 7).style = 'MyStyle_bottom'
    ws.cell(4, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(4, 7).value = 'Бугурусланское  РНУ'

    ws.merge_cells('G5:K5')
    ws.cell(5, 7).style = 'MyStyle_bottom'
    ws.cell(5, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(5, 7).value = name_subject

    ws.merge_cells('G6:K6')
    ws.cell(6, 7).style = 'MyStyle_bottom'
    ws.cell(6, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(6, 7).value = name_profession

    ws.merge_cells('G7:K7')
    ws.cell(7, 7).style = 'MyStyle_bottom'
    ws.cell(7, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(7, 7).value = datetime.datetime.now().strftime('%d.%m.%Y')

    ws.merge_cells('A10:A11')
    ws.cell(10, 1).style = 'MyStyle_border'
    ws.cell(10, 1).fill = fill_title
    ws.cell(10, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 1).value = 'Код опасного события'

    ws.merge_cells('B10:B11')
    ws.cell(10, 2).style = 'MyStyle_border'
    ws.cell(10, 2).fill = fill_title
    ws.cell(10, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 2).value = 'Опасность'

    ws.merge_cells('C10:C11')
    ws.cell(10, 3).style = 'MyStyle_border'
    ws.cell(10, 3).fill = fill_title
    ws.cell(10, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 3).value = 'Опасное событие'

    ws.merge_cells('D10:D11')
    ws.cell(10, 4).style = 'MyStyle_border'
    ws.cell(10, 4).fill = fill_title
    ws.cell(10, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 4).value = 'Наименование производственной деятельности/ производственного процесса/ операции/ источник опасности '

    ws.merge_cells('E10:E11')
    ws.cell(10, 5).style = 'MyStyle_border'
    ws.cell(10, 5).fill = fill_title
    ws.cell(10, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 5).value = 'Последствия опасного события/ наименование профессионального риска'

    ws.merge_cells('F10:G10')
    ws.cell(10, 6).style = 'MyStyle_border'
    ws.cell(10, 6).fill = fill_title
    ws.cell(10, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 6).value = 'Оценка профессионального риска, балл'

    ws.cell(11, 6).style = 'MyStyle_border'
    ws.cell(11, 6).fill = fill_title
    ws.cell(11, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 6).value = 'Весовой коэффициент, ТУ'

    ws.cell(11, 7).style = 'MyStyle_border'
    ws.cell(11, 7).fill = fill_title
    ws.cell(11, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 7).value = 'Весовой коэффициент, ВВ'

    ws.merge_cells('H10:I10')
    ws.cell(10, 8).style = 'MyStyle_border'
    ws.cell(10, 8).fill = fill_title
    ws.cell(10, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 8).value = 'Риск идентифицированной опасности по матрице оценки рисков'

    ws.cell(11, 8).style = 'MyStyle_border'
    ws.cell(11, 8).fill = fill_title
    ws.cell(11, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 8).value = 'Значение показателя риска опасности, ТУхВВ'

    ws.cell(11, 9).style = 'MyStyle_border'
    ws.cell(11, 9).fill = fill_title
    ws.cell(11, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 9).value = 'Уровень профессионального риска'

    ws.merge_cells('J10:J11')
    ws.cell(10, 10).style = 'MyStyle_border'
    ws.cell(10, 10).fill = fill_title
    ws.cell(10, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 10).value = 'Существующие меры управления профессиональными рисками'

    ws.merge_cells('K10:K11')
    ws.cell(10, 11).style = 'MyStyle_border'
    ws.cell(10, 11).fill = fill_title
    ws.cell(10, 11).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 11).value = 'Существующие меры управления профессиональными рисками'

    for i in range(1, 12):
        ws.cell(12, i).style = 'MyStyle_border'
        ws.cell(12, i).fill = fill_title
        ws.cell(12, i).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(12, i).value = i

    return ws