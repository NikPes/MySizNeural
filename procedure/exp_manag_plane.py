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


def export_management_plane():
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

    ws = create_title(wb, 1, 'План управления')
    # Выбираем события у которых увуличен расчетный показатель риска 15 и более

    select_to_plan_risk = (risk_mod.RisksListEvent.query.
                           join(risk_mod.ThemeRisksList,
                                risk_mod.ThemeRisksList.access_status == current_user.access_user).
                           join(risk_mod.RisksList,
                                risk_mod.RisksList.id_theme_risks == risk_mod.ThemeRisksList.id).
                           filter(and_(risk_mod.RisksListEvent.value_risk_indicator >= 15,
                                       risk_mod.RisksListEvent.id_risks_list == risk_mod.RisksList.id)).
                           all())

    list_div_pos = []
    first_row = 14
    for item_even_risk in select_to_plan_risk:
        ws.cell(first_row, 1).style = 'MyStyle_border'
        ws.cell(first_row, 1).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 1).value = first_row - 13

        select_list_div_for_event = (risk_mod.EventForDivPos.query.
                                     filter(and_(risk_mod.EventForDivPos.id_event == item_even_risk.id,
                                                 risk_mod.EventForDivPos.access_status == current_user.access_user)).
                                     all())
        list_div = []
        show_div_pos = 'что то пошло не так'
        for item_div_for_event in select_list_div_for_event:
            select_division = (div_mod.Division.query.
                               join(div_mod.DivPosition,
                                    div_mod.DivPosition.id == item_div_for_event.id_div_position).
                               filter(div_mod.Division.id == div_mod.DivPosition.id_division).
                               first())
            select_position = (div_mod.AllPosition.query.
                               join(div_mod.DivPosition,
                                    div_mod.DivPosition.id == item_div_for_event.id_div_position).
                               filter(div_mod.AllPosition.id == div_mod.DivPosition.id_position).
                               first())

            show_div_pos = show_div_pos + ' ' + select_position.position + ' - ' + select_division.division + '.'

            if select_division.id not in list_div:
                list_div.append(select_division.id)

            if item_div_for_event.id_div_position not in list_div_pos:
                list_div_pos.append(item_div_for_event.id_div_position)


        ws.cell(first_row, 2).style = 'MyStyle_border'
        ws.cell(first_row, 2).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 2).value = show_div_pos

        risk_list_select = risk_mod.RisksList.query.get(item_even_risk.id_risks_list)

        ws.cell(first_row, 3).style = 'MyStyle_border'
        ws.cell(first_row, 3).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 3).value = risk_list_select.name_risks_list

        ws.cell(first_row, 4).style = 'MyStyle_border'
        ws.cell(first_row, 4).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 4).value = item_even_risk.name_dangerous_event

        ws.cell(first_row, 5).style = 'MyStyle_border'
        ws.cell(first_row, 5).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 5).value = item_even_risk.name_source_danger

        ws.cell(first_row, 6).style = 'MyStyle_border'
        ws.cell(first_row, 6).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 6).value = item_even_risk.consequences

        ws.cell(first_row, 7).style = 'MyStyle_border'
        ws.cell(first_row, 7).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 7).value = item_even_risk.existing_measures

        current_year = datetime.date.today().year
        last_date = datetime.date(current_year, 12, 31)

        ws.cell(first_row, 8).style = 'MyStyle_border'
        ws.cell(first_row, 8).alignment = Alignment(horizontal='center', vertical='center',
                                                    wrap_text=True)
        ws.cell(first_row, 8).value = last_date.strftime('%d.%m.%Y')

        show_fio_responsible = ''
        for item_div in list_div:
            fio_responsible = work_log.ActionWorking.get_fio_responsible_division(division_id=item_div)
            div_responsible = div_mod.Division.query.get(item_div)

            show_fio_responsible = show_fio_responsible + ' ' + div_responsible.division + ' - ' + fio_responsible + '.'

        if show_fio_responsible != '':

            ws.cell(first_row, 9).style = 'MyStyle_border'
            ws.cell(first_row, 9).alignment = Alignment(horizontal='center', vertical='center',
                                                        wrap_text=True)
            ws.cell(first_row, 9).value = show_fio_responsible

        ws.cell(first_row, 10).style = 'MyStyle_border'
        ws.cell(first_row, 10).alignment = Alignment(horizontal='center', vertical='center',
                                                     wrap_text=True)

        first_row += 1

    ws = print_bottom_info(ws, first_row, list_div_pos)

    date_file_to_base = str(datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S"))
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = 'План управления рисками ' + current_user.login_user + ' ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='План управления рисками',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()

def print_bottom_info(ws, rows, list_div_position):
    rows += 4

    ws.merge_cells(f'A{rows}:C{rows}')
    ws.cell(rows, 1).style = 'MyStyle'
    ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows, 1).value = 'Начальник ЛПДС "Кротовка"'

    ws.cell(rows + 1, 5).style = 'MyStyle_bottom'
    ws.cell(rows + 1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 1, 5).value = ''

    ws.merge_cells(f'G{rows + 1}:H{rows + 1}')
    ws.cell(rows + 1, 7).style = 'MyStyle_bottom'
    ws.cell(rows + 1, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 1, 7).value = 'А.В. Егоров'

    ws.cell(rows + 2, 5).style = 'MyStyle'
    ws.cell(rows + 2, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 2, 5).font = Font(size=9)
    ws.cell(rows + 2, 5).value = '(подпись)'

    ws.merge_cells(f'G{rows + 2}:H{rows + 2}')
    ws.cell(rows + 2, 7).style = 'MyStyle'
    ws.cell(rows + 2, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 2, 7).font = Font(size=9)
    ws.cell(rows + 2, 7).value = 'И.О.Фамилия'

    rows += 6

    ws.merge_cells(f'A{rows}:C{rows}')
    ws.cell(rows, 1).style = 'MyStyle'
    ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows, 1).value = 'Ведущий специалист по ОТ ЛПДС "Кротовка"'

    ws.cell(rows + 1, 5).style = 'MyStyle_bottom'
    ws.cell(rows + 1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 1, 5).value = ''

    ws.merge_cells(f'G{rows + 1}:H{rows + 1}')
    ws.cell(rows + 1, 7).style = 'MyStyle_bottom'
    ws.cell(rows + 1, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 1, 7).value = 'Н.С. Песков'

    ws.cell(rows + 2, 5).style = 'MyStyle'
    ws.cell(rows + 2, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 2, 5).font = Font(size=9)
    ws.cell(rows + 2, 5).value = '(подпись)'

    ws.merge_cells(f'G{rows + 2}:H{rows + 2}')
    ws.cell(rows + 2, 7).style = 'MyStyle'
    ws.cell(rows + 2, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(rows + 2, 7).font = Font(size=9)
    ws.cell(rows + 2, 7).value = 'И.О.Фамилия'

    rows = rows + 6

    for item_div_pos in list_div_position:
        select_div_pos = div_mod.DivPosition.query.get(item_div_pos)

        fio_responsible = work_log.ActionWorking.get_fio_responsible_division(division_id=select_div_pos.id_division)

        if fio_responsible != '':

            select_working = work_mod.Working.query. \
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == select_div_pos.id_position). \
                filter(and_(work_mod.Working.id == work_mod.WorkingPosition.id_working,
                            work_mod.Working.id_division == select_div_pos.id_division)).first()
            if select_working:
                fio = select_working.fio.split()
                fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
                if fio_responsible == fio_show:
                    get_position =  div_mod.AllPosition.query.filter_by(id=select_div_pos.id_position).first()

                    ws.merge_cells(f'A{rows}:C{rows}')
                    ws.cell(rows, 1).style = 'MyStyle_bottom'
                    ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(rows, 1).value = get_position.position

                    ws.cell(rows, 5).style = 'MyStyle_bottom'
                    ws.cell(rows, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(rows, 5).value = ''

                    fio = select_working.fio.split()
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

def create_title(wb, index_shell, name_sheet):
    ws = wb.create_sheet(name_sheet, 0)
    wb.active = index_shell
    index_shell += 1
    col_width = ['10', '32', '20', '20', '32', '25', '32', '15', '15', '14']
    colwidth_num = 1
    for item in col_width:
        ws.column_dimensions[chr(colwidth_num + 64)].width = float(item)
        colwidth_num += 1

    ws.merge_cells('I1:J1')
    ws.cell(1, 9).style = 'MyStyle'
    ws.cell(1, 9).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(1, 9).value = 'УТВЕРЖДАЮ'

    select_role = risk_mod.STDRoleCommissionRisk.query.filter_by(name_role='План управления').first()
    select_member = (risk_mod.MemberCommissionRisk.query.
                     filter(and_(risk_mod.MemberCommissionRisk.id_role == select_role.id,
                                 risk_mod.MemberCommissionRisk.access_status == current_user.access_user)).
                     first())
    select_working = (work_mod.Working.query.get(select_member.id_member))
    show_position = 'Не определен'
    if select_working:
        show_position = work_log.ActionWorking.get_subject_working(select_working)

        if show_position.startswith("АУП "):
            show_position = show_position[4:]  # убираем 4 символа
        else:
            show_position = show_position
        show_position = show_position + ' ' + work_log.ActionWorking.get_position_working(select_working, type_position='Основная').position

    fio = select_working.fio.split()
    fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'

    ws.merge_cells('I2:J2')
    ws.cell(2, 9).style = 'MyStyle'
    ws.cell(2, 9).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(2, 9).value = show_position

    ws.merge_cells('I3:J3')
    ws.cell(3, 9).style = 'MyStyle'
    ws.cell(3, 9).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(3, 9).value = '___________________' + fio_show


    ws.cell(4, 9).style = 'MyStyle'
    ws.cell(4, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(4, 9).value = 'подпись'

    ws.merge_cells('I5:J5')
    ws.cell(5, 9).style = 'MyStyle'
    ws.cell(5, 9).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(5, 9).value = '"___" ___________ 20___г'

    ws.merge_cells('A8:J8')
    ws.cell(8, 1).style = 'MyStyle'
    ws.cell(8, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(8, 1).value = 'План управления профессианальными рисками'

    ws.merge_cells('A9:J9')
    ws.cell(9, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(9, 1).value = 'ПАО "Транснефть", АО "Транснефть-Приволга", Бугурусланское РНУ, ЛПДС "Кротовка"'
    # ws.cell(9, 1).style = 'MyStyle_bottom'

    ws.merge_cells('A10:J10')
    ws.cell(10, 1).style = 'MyStyle'
    ws.cell(10, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 1).value = '(ПАО “Транснефть”, ОСТ, филиал, структурное подразделение)'

    # for col in range(1, 11):  # от колонки A (1) до J (10)
    #     ws.cell(10, col).style = 'MyStyle_bottom'

    ws.cell(12, 1).style = 'MyStyle_border'
    ws.cell(12, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 1).value = '№ п/п'

    ws.cell(12, 2).style = 'MyStyle_border'
    ws.cell(12, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 2).value = 'Наименование профессии/должности'

    ws.cell(12, 3).style = 'MyStyle_border'
    ws.cell(12, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 3).value = 'Опасность'

    ws.cell(12, 4).style = 'MyStyle_border'
    ws.cell(12, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 4).value = 'Опасное событие'

    ws.cell(12, 5).style = 'MyStyle_border'
    ws.cell(12, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 5).value = ('Наименование производственной деятельности/ производственного процесса/ операции/источник '
                            'опасности')

    ws.cell(12, 6).style = 'MyStyle_border'
    ws.cell(12, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 6).value = 'Последствия опасного события/ наименование риска'

    ws.cell(12, 7).style = 'MyStyle_border'
    ws.cell(12, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 7).value = 'Содержание мероприятий по управлению профессианальным риском'

    ws.cell(12, 8).style = 'MyStyle_border'
    ws.cell(12, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 8).value = 'Срок выполнения мероприятий'

    ws.cell(12, 9).style = 'MyStyle_border'
    ws.cell(12, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 9).value = 'Владелец риска – лицо ответственное за выполнение мероприятий (И.О. Фамилия, должность)'

    ws.cell(12, 10).style = 'MyStyle_border'
    ws.cell(12, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(12, 10).value = 'Отметка о выполнении мероприятий'

    for i in range(1, 11):
        ws.cell(13, i).style = 'MyStyle_border'
        ws.cell(13, i).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(13, i).value = i

    return ws