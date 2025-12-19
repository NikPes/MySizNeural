import datetime

import openpyxl as oxl
from flask_login import current_user
from openpyxl.styles import Alignment
from sqlalchemy import and_

from app import db
from config import basedir
import procedure.clear_name_file as cf
import models.instruction_models as inst_mod
import models.subject_models as subj_mod
import models.division_models as div_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log
import models.programme_learning_models as prog_mod
import models.downloads_models as down_mod
import procedure.excel_set as excel_set

progress_bar = 0


#
# def auto_height(ws=None):
#     if ws is None:
#         return False
#     col_width = []
#     max_height = 50
#     for i in range(len(next(ws.iter_rows()))):
#         col_letter = get_column_letter(i + 1)
#
#         col_width.append(ws.column_dimensions[col_letter].width)
#
#     for i, row in enumerate(ws):
#         default_height = 12.5  # Corresponding to font size 12
#
#         multiples_of_font_size = [default_height]
#         for j, cell in enumerate(row):
#             if cell.value is not None:
#                 mul = 0
#                 for v in str(cell.value).split('\n'):
#                     mul += (math.ceil(len(v) / col_width[j]) * cell.font.size) * 1.1
#
#                 if mul > 0:
#                     multiples_of_font_size.append(mul)
#
#         original_height = ws.row_dimensions[i + 1].height
#         if original_height is None:
#             original_height = default_height
#
#         new_height = max(multiples_of_font_size)
#         if original_height < new_height:
#             if new_height < max_height:
#                 ws.row_dimensions[i + 1].height = new_height
#             else:
#                 ws.row_dimensions[i + 1].height = max_height
#     return ws


def export_acquaintance_instruction():
    wb = oxl.Workbook()
    fill_title = excel_set.add_style(wb=wb)
    ws = wb.active
    ws.set_printer_settings(orientation='landscape', paper_size=9)

    select_type_inst = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='Внешние').first()
    select_instruction = inst_mod.InstructionWPD.query. \
        order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
        filter(inst_mod.InstructionWPD.id_type_instruction != select_type_inst.id). \
        join(div_mod.Division, div_mod.Division.access_status == current_user.access_user). \
        join(div_mod.DivPosition, div_mod.DivPosition.id_division == div_mod.Division.id). \
        join(prog_mod.ListPositionInProgramme,
             prog_mod.ListPositionInProgramme.id_div_position == div_mod.DivPosition.id). \
        join(prog_mod.InstructionInProgramme,
             prog_mod.InstructionInProgramme.id_programme == prog_mod.ListPositionInProgramme.
             id_programme_learning). \
        distinct(inst_mod.InstructionWPD.index_instruction). \
        filter(inst_mod.InstructionWPD.id == prog_mod.InstructionInProgramme.id_instruction).all()

    index_shell = 0
    for item in select_instruction:
        name_shell = item.index_instruction
        ws = wb.create_sheet(name_shell, 0)
        wb.active = index_shell
        index_shell += 1

        ws.column_dimensions[chr(1 + 64)].width = 5.5
        ws.column_dimensions[chr(2 + 64)].width = 20
        ws.column_dimensions[chr(3 + 64)].width = 20
        ws.column_dimensions[chr(4 + 64)].width = 16
        ws.column_dimensions[chr(5 + 64)].width = 18

        ws.merge_cells('A1:E1')
        ws.cell(1, 1).style = 'MyStyleNoBorder'
        ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(1, 1).value = 'Лист ознакомления'

        ws.merge_cells('A2:E2')
        ws.cell(2, 1).style = 'MyStyleNoBorder'
        ws.cell(2, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(2, 1).value = item.name_instruction

        ws.merge_cells('A3:E3')
        ws.cell(3, 1).style = 'MyStyleNoBorder'
        ws.cell(3, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(3, 1).value = item.index_instruction

        ws.cell(4, 1).style = 'MyTitle'
        ws.cell(4, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(4, 1).value = '№\nп/п'
        ws.cell(4, 1).fill = fill_title

        ws.cell(4, 2).style = 'MyTitle'
        ws.cell(4, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(4, 2).value = 'Ф.И.О.'
        ws.cell(4, 2).fill = fill_title

        ws.cell(4, 3).style = 'MyTitle'
        ws.cell(4, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(4, 3).value = 'Должность/ профессия'
        ws.cell(4, 3).fill = fill_title

        ws.cell(4, 4).style = 'MyTitle'
        ws.cell(4, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(4, 4).value = 'Дата'
        ws.cell(4, 4).fill = fill_title

        ws.cell(4, 5).style = 'MyTitle'
        ws.cell(4, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(4, 5).value = 'Подпись в ознакомлении'
        ws.cell(4, 5).fill = fill_title

        ws.cell(5, 1).style = 'MyStyle'
        ws.cell(5, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(5, 1).value = '1'

        ws.cell(5, 2).style = 'MyStyle'
        ws.cell(5, 2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(5, 2).value = 'Песков Николай Сергеевич'

        ws.cell(5, 3).style = 'MyStyle'
        ws.cell(5, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(5, 3).value = 'Ведущий специалист по ОТ'

        ws.cell(5, 4).style = 'MyStyle'
        ws.cell(5, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(5, 4).number_format = 'dd.mm.yyyy'
        ws.cell(5, 4).value = datetime.date(2020, 12, 10)

        ws.cell(5, 5).style = 'MyStyle'
        ws.cell(5, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws = excel_set.auto_height(ws=ws)
        for i in range(2, 15):
            ws.cell(i + 4, 1).style = 'MyStyle'
            ws.cell(i + 4, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(i + 4, 1).value = str(i)

            ws.cell(i + 4, 2).style = 'MyStyle'
            ws.cell(i + 4, 2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            ws.cell(i + 4, 2).value = ''
            ws.row_dimensions[i + 4].height = 22

            ws.cell(i + 4, 3).style = 'MyStyle'
            ws.cell(i + 4, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

            ws.cell(i + 4, 4).style = 'MyStyle'
            ws.cell(i + 4, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(i + 4, 4).number_format = 'YYYY MMM DD'

            ws.cell(i + 4, 5).style = 'MyStyle'
            ws.cell(i + 4, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    date_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    date_file = date_file_to_base.replace(":", "-")
    name_file_excel = 'Ознакомление с инструкциями ОТ ' + current_user.login_user + ' ' + date_file + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Ознакомление с инструкциями ОТ',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()


def export_delivery_instruction(begin_date=None, end_date=None):
    wb = oxl.Workbook()
    fill_title = excel_set.add_style(wb=wb)
    ws = wb.active
    ws.title = 'Выдача инструкций'
    ws.set_printer_settings(orientation='landscape', paper_size=9)
    create_title_table_delivery_instruction(ws=ws, fill_title=fill_title)

    list_date = []
    list_unique_date = []
    select_registration_journal = inst_mod.JournalInstructionPWD.query. \
        order_by(inst_mod.JournalInstructionPWD.index_instruction.asc(),
                 inst_mod.JournalInstructionPWD.date_records.asc()). \
        filter(and_(inst_mod.JournalInstructionPWD.access_status == current_user.access_user,
                    begin_date <= inst_mod.JournalInstructionPWD.date_records,
                    inst_mod.JournalInstructionPWD.date_records <= end_date)).all()

    for item_journal in select_registration_journal:
        list_date.append(item_journal.date_records)
    list_set = set(list_date)
    list_unique_date = (list(list_set))
    select_division = div_mod.Division.query.filter_by(access_status=current_user.access_user).all()
    select_type_inst = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='Внешние').first()
    num_row = 2
    for item_date in list_unique_date:
        for item_div in select_division:
            if work_mod.Working.query.filter_by(id_financially_responsible_division=item_div.id).first():
                select_financially = work_mod.Working.query. \
                    filter_by(id_financially_responsible_division=item_div.id).first()
                select_position = work_log.ActionWorking.get_position_working(select_financially, 'Основная')
                if select_position:
                    fio = select_financially.fio.split()
                    fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
                    show_financially = select_position.position + ' ' + fio_show
                else:
                    show_financially = 'Не назначена должность'
            else:
                show_financially = 'Не назначен'

            select_instruction = inst_mod.InstructionWPD.query. \
                order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
                filter(inst_mod.InstructionWPD.id_type_instruction != select_type_inst.id). \
                join(div_mod.DivPosition, div_mod.DivPosition.id_division == item_div.id). \
                join(prog_mod.ListPositionInProgramme,
                     prog_mod.ListPositionInProgramme.id_div_position == div_mod.DivPosition.id). \
                join(prog_mod.ProgrammeLearning,
                     prog_mod.ProgrammeLearning.id == prog_mod.ListPositionInProgramme.id_programme_learning). \
                join(prog_mod.InstructionInProgramme,
                     prog_mod.InstructionInProgramme.id_programme == prog_mod.ProgrammeLearning.id). \
                join(inst_mod.JournalInstructionPWD,
                     inst_mod.JournalInstructionPWD.date_records == item_date). \
                order_by(inst_mod.JournalInstructionPWD.date_records.asc()). \
                filter(inst_mod.JournalInstructionPWD.date_records == item_date). \
                filter(and_(inst_mod.InstructionWPD.id == prog_mod.InstructionInProgramme.id_instruction,
                            inst_mod.InstructionWPD.index_instruction == inst_mod.JournalInstructionPWD.
                            index_instruction)). \
                distinct(inst_mod.InstructionWPD.index_instruction). \
                all()

            for item_instruction in select_instruction:
                num_row += 1
                ws.cell(num_row, 1).style = 'MyStyle'
                ws.cell(num_row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 1).value = str(num_row - 2)

                ws.cell(num_row, 2).style = 'MyStyle'
                ws.cell(num_row, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 2).value = item_date.strftime("%d.%m.%Y")

                ws.cell(num_row, 3).style = 'MyStyle'
                ws.cell(num_row, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                ws.cell(num_row, 3).value = item_instruction.index_instruction

                ws.cell(num_row, 4).style = 'MyStyle'
                ws.cell(num_row, 4).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                ws.cell(num_row, 4).value = item_instruction.name_instruction

                ws.cell(num_row, 5).style = 'MyStyle'
                ws.cell(num_row, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 5).value = item_div.division

                ws.cell(num_row, 6).style = 'MyStyle'
                ws.cell(num_row, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 6).value = '1'

                ws.cell(num_row, 7).style = 'MyStyle'
                ws.cell(num_row, 7).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                ws.cell(num_row, 7).value = show_financially

                ws.cell(num_row, 8).style = 'MyStyle'
                ws.cell(num_row, 8).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                ws.cell(num_row, 8).value = ''

            ws = excel_set.auto_height(ws=ws)

    date_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    date_file = date_file_to_base.replace(":", "-")
    name_file_excel = 'Журнал выдачи инструкций ' + current_user.login_user + ' ' + date_file + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Журнал выдачи инструкций',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()

    global progress_bar
    progress_bar = 100
    return False


def export_registration_instruction(begin_date=None, end_date=None):
    wb = oxl.Workbook()
    fill_title = excel_set.add_style(wb=wb)
    ws = wb.active
    ws.title = 'Учет инструкций'
    ws.set_printer_settings(orientation='landscape', paper_size=9)
    create_title_table_registration_instruction(ws=ws, fill_title=fill_title)
    select_registration_journal = inst_mod.JournalInstructionPWD.query. \
        order_by(inst_mod.JournalInstructionPWD.index_instruction.asc(),
                 inst_mod.JournalInstructionPWD.date_records.asc()). \
        filter(and_(inst_mod.JournalInstructionPWD.access_status == current_user.access_user,
                    begin_date <= inst_mod.JournalInstructionPWD.date_records,
                    inst_mod.JournalInstructionPWD.date_records <= end_date)).all()
    ws = create_title_table_registration_instruction(ws=ws, fill_title=fill_title)
    num_row = 2
    for item in select_registration_journal:
        num_row += 1
        ws.cell(num_row, 1).style = 'MyStyle'
        ws.cell(num_row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num_row, 1).value = str(num_row - 2)

        ws.cell(num_row, 2).style = 'MyStyle'
        ws.cell(num_row, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num_row, 2).value = item.date_records.strftime("%d.%m.%Y") \
            if item.date_records else '-'

        ws.cell(num_row, 3).style = 'MyStyle'
        ws.cell(num_row, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(num_row, 3).value = item.name_instruction

        ws.cell(num_row, 4).style = 'MyStyle'
        ws.cell(num_row, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num_row, 4).value = item.date_confirmation.strftime("%d.%m.%Y") \
            if item.date_confirmation else '-'

        ws.cell(num_row, 5).style = 'MyStyle'
        ws.cell(num_row, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num_row, 5).value = item.index_instruction

        ws.cell(num_row, 6).style = 'MyStyle'
        ws.cell(num_row, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num_row, 6).value = item.date_plane_verification.strftime("%d.%m.%Y") \
            if item.date_plane_verification else '-'

        ws.cell(num_row, 7).style = 'MyStyle'
        ws.cell(num_row, 7).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(num_row, 7).value = item.accounting_person

        ws.cell(num_row, 8).style = 'MyStyle'
        ws.cell(num_row, 8).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(num_row, 8).value = ''

    ws = excel_set.auto_height(ws=ws)

    date_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    date_file = date_file_to_base.replace(":", "-")
    name_file_excel = 'Журнал учета инструкций ' + current_user.login_user + ' ' + date_file + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Журнал учета инструкций',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()

    global progress_bar
    progress_bar = 100
    return False


def create_title_table_delivery_instruction(ws=None, fill_title=None):
    ws.column_dimensions[chr(1 + 64)].width = 6
    ws.column_dimensions[chr(2 + 64)].width = 16
    ws.column_dimensions[chr(3 + 64)].width = 22
    ws.column_dimensions[chr(4 + 64)].width = 60
    ws.column_dimensions[chr(5 + 64)].width = 22
    ws.column_dimensions[chr(6 + 64)].width = 16
    ws.column_dimensions[chr(7 + 64)].width = 24
    ws.column_dimensions[chr(8 + 64)].width = 20

    ws.cell(1, 1).style = 'MyTitle'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = '№\nп/п'
    ws.cell(1, 1).fill = fill_title

    ws.cell(1, 2).style = 'MyTitle'
    ws.cell(1, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 2).value = 'Дата выдачи инструкции'
    ws.cell(1, 2).fill = fill_title

    ws.cell(1, 3).style = 'MyTitle'
    ws.cell(1, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 3).value = 'Обозначение инструкции'
    ws.cell(1, 3).fill = fill_title

    ws.cell(1, 4).style = 'MyTitle'
    ws.cell(1, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 4).value = 'Наименование инструкции'
    ws.cell(1, 4).fill = fill_title

    ws.cell(1, 5).style = 'MyTitle'
    ws.cell(1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 5).value = 'Подразделение, которому выдана инструкция)'
    ws.cell(1, 5).fill = fill_title

    ws.cell(1, 6).style = 'MyTitle'
    ws.cell(1, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 6).value = 'Количество выданных экземпляров'
    ws.cell(1, 6).fill = fill_title

    ws.cell(1, 7).style = 'MyTitle'
    ws.cell(1, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 7).value = 'Должность, Ф.И.О. получателя'
    ws.cell(1, 7).fill = fill_title

    ws.cell(1, 8).style = 'MyTitle'
    ws.cell(1, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 8).value = 'Подпись получателя инструкции'
    ws.cell(1, 8).fill = fill_title

    for i in range(1, 9):
        ws.cell(2, i).style = 'MyTitle'
        ws.cell(2, i).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(2, i).value = str(i)
        ws.cell(2, i).fill = fill_title

    return ws


def create_title_table_registration_instruction(ws=None, fill_title=None):
    ws.column_dimensions[chr(1 + 64)].width = 6
    ws.column_dimensions[chr(2 + 64)].width = 16
    ws.column_dimensions[chr(3 + 64)].width = 60
    ws.column_dimensions[chr(4 + 64)].width = 20
    ws.column_dimensions[chr(5 + 64)].width = 22
    ws.column_dimensions[chr(6 + 64)].width = 16
    ws.column_dimensions[chr(7 + 64)].width = 20
    ws.column_dimensions[chr(8 + 64)].width = 20

    ws.cell(1, 1).style = 'MyTitle'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = '№\nп/п'
    ws.cell(1, 1).fill = fill_title

    ws.cell(1, 2).style = 'MyTitle'
    ws.cell(1, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 2).value = 'Дата учета'
    ws.cell(1, 2).fill = fill_title

    ws.cell(1, 3).style = 'MyTitle'
    ws.cell(1, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 3).value = 'Наименование инструкции'
    ws.cell(1, 3).fill = fill_title

    ws.cell(1, 4).style = 'MyTitle'
    ws.cell(1, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 4).value = 'Дата утверждения инструкции'
    ws.cell(1, 4).fill = fill_title

    ws.cell(1, 5).style = 'MyTitle'
    ws.cell(1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 5).value = 'Обозначение инструкции (номер)'
    ws.cell(1, 5).fill = fill_title

    ws.cell(1, 6).style = 'MyTitle'
    ws.cell(1, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 6).value = 'Плановый срок проверки инструкции'
    ws.cell(1, 6).fill = fill_title

    ws.cell(1, 7).style = 'MyTitle'
    ws.cell(1, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 7).value = 'Должность, Ф.И.О. лица, проводившего учет'
    ws.cell(1, 7).fill = fill_title

    ws.cell(1, 8).style = 'MyTitle'
    ws.cell(1, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 8).value = 'Подпись лица, проводившего учет'
    ws.cell(1, 8).fill = fill_title

    for i in range(1, 9):
        ws.cell(2, i).style = 'MyTitle'
        ws.cell(2, i).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(2, i).value = str(i)
        ws.cell(2, i).fill = fill_title

    return ws


def create_title_table_list_instruction(ws=None, fill_title=None):
    ws.cell(11, 1).style = 'MyTitle'
    ws.cell(11, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 1).value = '№\nп/п'
    ws.cell(11, 1).fill = fill_title

    ws.cell(11, 2).style = 'MyTitle'
    ws.cell(11, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 2).value = 'Обозначение инструкции (номер)'
    ws.cell(11, 2).fill = fill_title

    ws.cell(11, 3).style = 'MyTitle'
    ws.cell(11, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 3).value = 'Наименование инструкции'
    ws.cell(11, 3).fill = fill_title

    return ws


def edit_instruction(type_inst=None, date_of_approval=None):
    date_of_approval_clear = date_of_approval.replace('-', '')
    new_date = datetime.datetime.strptime(date_of_approval_clear, '%Y%m%d').date()
    year = new_date.timetuple().tm_year
    select_type_inst = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd=type_inst).first()
    select_instruction = inst_mod.InstructionWPD.query.filter_by(id_type_instruction=select_type_inst.id).all()
    date = datetime.datetime.strptime(date_of_approval_clear, '%Y%m%d').date()
    for item in select_instruction:
        item.date_confirmation = date
        str_index = item.index_instruction

        str_index = str_index[:len(str_index) - 4] + str(year) + str_index[len(str_index):]
        item.index_instruction = str_index
        db.session.add(item)

    db.session.commit()


def export_list_instruction(type_inst=None, text_title=None):
    current_now_date = datetime.datetime.now().date()

    select_subject = subj_mod.Subject.query.filter_by(access_status=current_user.access_user).all()
    for item_subject in select_subject:
        wb = oxl.Workbook()
        fill_title = excel_set.add_style(wb=wb)
        select_list_division = subj_mod.SubjectDiv.query. \
            filter(subj_mod.SubjectDiv.id_subject == item_subject.id).all()
        select_list_division_count = subj_mod.SubjectDiv.query. \
            filter(subj_mod.SubjectDiv.id_subject == item_subject.id).count()
        select_type_inst = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd=type_inst).first()
        index_shell = 0
        boo = False
        if select_list_division_count > 1:

            select_instruction = inst_mod.InstructionWPD.query. \
                order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
                filter(inst_mod.InstructionWPD.id_type_instruction == select_type_inst.id). \
                join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_subject == item_subject.id). \
                join(div_mod.Division, div_mod.Division.id == subj_mod.SubjectDiv.id_division). \
                join(div_mod.DivPosition, div_mod.DivPosition.id_division == div_mod.Division.id). \
                join(prog_mod.ListPositionInProgramme,
                     prog_mod.ListPositionInProgramme.id_div_position == div_mod.DivPosition.id). \
                join(prog_mod.ThemeInProgramme,
                     prog_mod.ThemeInProgramme.id_programme_learning == prog_mod.ListPositionInProgramme.
                     id_programme_learning).\
                join(prog_mod.TimeInstructionInTheme,
                     prog_mod.TimeInstructionInTheme.id_theme_in_programme == prog_mod.ThemeInProgramme.id). \
                distinct(inst_mod.InstructionWPD.index_instruction). \
                filter(inst_mod.InstructionWPD.id == prog_mod.TimeInstructionInTheme.id_instruction).\
                all()

            # create all list instruction................................................
            subject_title = item_subject.name_subject[0:24]
            ws = create_title(wb, index_shell, current_now_date, subject_title)

            ws.merge_cells('A8:C8')
            ws.cell(8, 1).style = 'MyTitleNoBorder'
            ws.cell(8, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(8, 1).value = text_title

            ws.merge_cells('A9:C9')
            ws.cell(9, 1).style = 'MyTitleNoBorder'
            ws.cell(9, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(9, 1).value = 'для ' + item_subject.name_subject

            ws = create_title_table_list_instruction(ws=ws, fill_title=fill_title)

            num_row = 11
            for item_instr in select_instruction:
                num_row += 1
                ws.cell(num_row, 1).style = 'MyStyle'
                ws.cell(num_row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 1).value = str(num_row - 11)

                ws.cell(num_row, 2).style = 'MyStyle'
                ws.cell(num_row, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 2).value = item_instr.index_instruction

                ws.cell(num_row, 3).style = 'MyStyle'
                ws.cell(num_row, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                ws.cell(num_row, 3).value = item_instr.name_instruction

        # create list instruction to Division............................................
        for item_list_div in select_list_division:
            select_division = div_mod.Division.query.filter_by(id=item_list_div.id_division).first()
            select_instruction = inst_mod.InstructionWPD.query. \
                order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
                filter(inst_mod.InstructionWPD.id_type_instruction == select_type_inst.id). \
                join(div_mod.DivPosition, div_mod.DivPosition.id_division == item_list_div.id_division). \
                join(prog_mod.ListPositionInProgramme,
                     prog_mod.ListPositionInProgramme.id_div_position == div_mod.DivPosition.id). \
                join(prog_mod.ThemeInProgramme,
                     prog_mod.ThemeInProgramme.id_programme_learning == prog_mod.ListPositionInProgramme.
                     id_programme_learning). \
                join(prog_mod.TimeInstructionInTheme, prog_mod.TimeInstructionInTheme.id_theme_in_programme ==
                     prog_mod.ThemeInProgramme.id).\
                distinct(inst_mod.InstructionWPD.index_instruction). \
                filter(inst_mod.InstructionWPD.id == prog_mod.TimeInstructionInTheme.id_instruction).all()

            subject_title = select_division.division[0:24]
            ws = create_title(wb, index_shell, current_now_date, subject_title)

            ws.merge_cells('A8:C8')
            ws.cell(8, 1).style = 'MyTitleNoBorder'
            ws.cell(8, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(8, 1).value = text_title

            ws.merge_cells('A9:C9')
            ws.cell(9, 1).style = 'MyTitleNoBorder'
            ws.cell(9, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(9, 1).value = 'для ' + select_division.division

            ws = create_title_table_list_instruction(ws=ws, fill_title=fill_title)

            num_row = 11
            for item_instr in select_instruction:
                boo = True
                num_row += 1
                ws.cell(num_row, 1).style = 'MyStyle'
                ws.cell(num_row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 1).value = str(num_row - 11)

                ws.cell(num_row, 2).style = 'MyStyle'
                ws.cell(num_row, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_row, 2).value = item_instr.index_instruction

                ws.cell(num_row, 3).style = 'MyStyle'
                ws.cell(num_row, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                ws.cell(num_row, 3).value = item_instr.name_instruction

            if work_mod.Working.query.filter_by(id_financially_responsible_division=select_division.id).first():
                select_financially = work_mod.Working.query. \
                    filter_by(id_financially_responsible_division=select_division.id).first()
                select_position = work_log.ActionWorking.get_position_working(select_financially, 'Основная')

                fio = select_financially.fio.split()
                fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
                show_member_approve = select_position.position + ' ' + select_division.division + \
                                      '                                  ' + fio_show
            else:
                show_member_approve = 'Не назначен'
            num_row += 4
            ws.merge_cells('A' + str(num_row) + ':C' + str(num_row))
            ws.cell(num_row, 1).style = 'MyTitleNoBorder'
            ws.cell(num_row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(num_row, 1).value = show_member_approve

            ws = excel_set.auto_height(ws=ws)
        if boo:
            date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
            date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
            name_file_excel = 'Перечень инструкций ' + type_inst + ' ' + item_subject.name_subject + ' ' + \
                              current_user.login_user + ' ' + date_file + '.xlsx'
            name_file_excel = cf.clear_name_file(name_file_excel)
            href = basedir + '/download/' + name_file_excel
            wb.save(href)
            wb.close()
            link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                               href_file=href,
                                               date_create=date_file_to_base,
                                               description='Перечень инструкций ' + type_inst,
                                               access_status=current_user.access_user)

            db.session.add(link_file)
            db.session.commit()


def create_title(wb, index_shell, current_now_date, subject_title):
    ws = wb.create_sheet(subject_title, 0)
    wb.active = index_shell
    index_shell += 1

    ws.column_dimensions[chr(1 + 64)].width = 4
    ws.column_dimensions[chr(2 + 64)].width = 20
    ws.column_dimensions[chr(3 + 64)].width = 80

    role = inst_mod.STDRoleListInstruction.query.filter_by(role_list_instruction='Согласует').first()
    select_member_conspirator = None
    if inst_mod.MemberInstructionCommission.query. \
            filter(and_(inst_mod.MemberInstructionCommission.id_std_role == role.id,
                        inst_mod.MemberInstructionCommission.access_status == current_user.access_user)).first():
        select_member = inst_mod.MemberInstructionCommission.query. \
            filter(and_(inst_mod.MemberInstructionCommission.id_std_role == role.id,
                        inst_mod.MemberInstructionCommission.access_status == current_user.access_user)).first()
        select_member_conspirator = work_mod.Working.query.filter_by(id=select_member.id_working).first()
        select_position = work_log.ActionWorking.get_position_working(select_member_conspirator, 'Основная')
        show_position = select_position.position

        fio = select_member_conspirator.fio.split()
        fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    else:
        show_position = 'Не назначен'
        fio_show = 'Не назначен'

    name_subject = 'Не назначено'
    if select_member_conspirator:
        name_subject = work_log.ActionWorking.get_subject_working(select_member_conspirator)

    ws.merge_cells('A1:B1')
    ws.cell(1, 1).style = 'MyTitleNoBorder'
    ws.cell(1, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = 'СОГЛАСОВАНО'

    ws.merge_cells('A2:B2')
    ws.cell(2, 1).style = 'MyStyleNoBorder'
    ws.cell(2, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(2, 1).value = show_position

    ws.merge_cells('A3:B3')
    ws.cell(3, 1).style = 'MyTitleNoBorder'
    ws.cell(3, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(3, 1).value = name_subject

    ws.merge_cells('A5:B5')
    ws.cell(5, 1).style = 'MyTitleNoBorder'
    ws.cell(5, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(5, 1).value = '_____________ ' + fio_show

    ws.merge_cells('A6:B6')
    ws.cell(6, 1).style = 'MyTitleNoBorder'
    ws.cell(6, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.cell(6, 1).value = current_now_date.strftime("%d.%m.%Y")

    role = inst_mod.STDRoleListInstruction.query.filter_by(role_list_instruction='Утверждает').first()
    select_member_approve = None
    if inst_mod.MemberInstructionCommission.query. \
            filter(and_(inst_mod.MemberInstructionCommission.id_std_role == role.id,
                        inst_mod.MemberInstructionCommission.access_status == current_user.access_user)).first():
        select_member = inst_mod.MemberInstructionCommission.query. \
            filter(and_(inst_mod.MemberInstructionCommission.id_std_role == role.id,
                        inst_mod.MemberInstructionCommission.access_status == current_user.access_user)).first()
        select_member_approve = work_mod.Working.query.filter_by(id=select_member.id_working).first()
        select_position = work_log.ActionWorking.get_position_working(select_member_approve, 'Основная')
        show_position = select_position.position

        fio = select_member_approve.fio.split()
        fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    else:
        show_position = 'Не назначен'
        fio_show = 'Не назначен'

    name_subject = 'Не назначено'
    if select_member_approve:
        name_subject = work_log.ActionWorking.get_subject_working(select_member_approve)

    ws.cell(1, 3).style = 'MyTitleNoBorder'
    ws.cell(1, 3).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(1, 3).value = 'Утверждает'

    ws.cell(2, 3).style = 'MyTitleNoBorder'
    ws.cell(2, 3).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(2, 3).value = show_position

    ws.cell(3, 3).style = 'MyTitleNoBorder'
    ws.cell(3, 3).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(3, 3).value = name_subject

    ws.cell(5, 3).style = 'MyTitleNoBorder'
    ws.cell(5, 3).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(5, 3).value = '_____________ ' + fio_show

    ws.cell(6, 3).style = 'MyTitleNoBorder'
    ws.cell(6, 3).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(6, 3).value = current_now_date.strftime("%d.%m.%Y")

    ws.merge_cells('A7:C7')
    ws.cell(7, 1).style = 'MyTitleNoBorder'
    ws.cell(7, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(7, 1).value = 'ПЕРЕЧЕНЬ'

    return ws


