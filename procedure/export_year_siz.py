import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side
from collections import namedtuple
from datetime import datetime
import time
from sqlalchemy import and_
import datetime
import calendar
import difflib

from app import db
from config import basedir
from flask_login import current_user
import models.working_models as work_mod
import logic_models.working_logic as work_log
import models.group_siz_models as siz_mod
import models.in_ikar_models as ik_mod
import models.subject_models as subj_mod
import models.downloads_models as down_mod
import models.division_models as div_mod

progress_bar = 0


def progress(rows, index):
    global progress_bar
    progress_bar = round(100 / rows * index)


def temp_def():
    select_subject = subj_mod.SubjectDiv.query.\
        join(subj_mod.Subject, subj_mod.Subject.access_status == current_user.access_user).\
        filter(subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).all()
    for item_subject in select_subject:
        item_div = div_mod.Division.query.get(item_subject.id_division)
        if work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all():
            select_working = work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all()
            for item_working in select_working:
                select_id_group = work_log.ActionWorking.get_group_siz_working(item_working)
                for item_group in select_id_group:
                    show_gender = work_mod.STDGender.query.get(item_group.id_gender)
                    # print(show_gender.gender + '  ' + item_working.fio)


def year_siz_order(year_file, full_provision, year):
    full_provision = int(full_provision)
    year = int(year)
    begin_date = datetime.date(year, 1, 1)
    end_date = datetime.date(year, 12, 31)
    now = datetime.datetime.now()
    current_date = now.date()

    # Ключи от 1 до 12 соответствуют месяцам года
    month_cell = {1: 10, 2: 12, 3: 14, 4: 83, 5: 85, 6: 87,
                  7: 156, 8: 158, 9: 160, 10: 229, 11: 231, 12: 233}

    info_file_to_base = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    info_file = info_file_to_base.replace(":", "-")
    this_name = f'Информация годовая заявка {current_user.login_user} {info_file} на {year}.txt'
    name_file_info = open(f'{basedir}/download/{this_name}', 'w')
    href_info = f'{basedir}/download/{this_name}'

    wb = oxl.load_workbook(year_file)
    wb.guess_types = True
    ws = wb.active
    setup_excel_style(wb)

    rows = ws.max_row
    size_not_found = []
    select_subject = get_select_subject()

    for row_i in range(1, rows):
        select_name_siz, boo_size_rows = process_row(ws, row_i, name_file_info, size_not_found)

        if select_name_siz and not boo_size_rows:
            process_workers(ws, row_i, select_subject, select_name_siz, month_cell, begin_date, end_date,
                            full_provision)

        if select_name_siz and boo_size_rows:
            process_size_rows(ws, row_i, select_subject, select_name_siz, month_cell, begin_date, end_date,
                              full_provision)

    time.sleep(5)
    name_file_info.close()

    save_and_commit(wb, year, current_user)


def setup_excel_style(wb):
    xl_style = NamedStyle('MyStyleXLS')
    xl_style.font = Font(name='Franklin Gothic Book', size=11, bold=True, italic=False, underline='none',
                         strike=False, color='FF000000')
    xl_style.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style)

def get_select_subject():
    return subj_mod.SubjectDiv.query.\
        join(subj_mod.Subject, subj_mod.Subject.access_status == current_user.access_user).\
        filter(subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).all()


def process_row(ws, row_i, name_file_info, size_not_found):
    select_name_siz = False
    boo_size_rows = False
    if str(ws.cell(row_i, 4).value) == '#@' and str(ws.cell(row_i + 1, 4).value) != '#@':
        boo_size_rows = True
        select_name_siz = siz_mod.AllSiz.query.filter_by(name_to_order=str(ws.cell(row_i + 1, 4).value)).first()
        if select_name_siz:
            name_file_info.write(f'ок xls{ws.cell(row_i + 1, 4).value}   {select_name_siz.siz_name}\n')
        else:
            size_not_found.append(f'{ws.cell(row_i + 1, 4).value}{row_i}')
    else:
        select_name_siz = siz_mod.AllSiz.query.filter_by(name_to_order=str(ws.cell(row_i, 3).value)).first()
        if select_name_siz:
            name_file_info.write(f'ок xls{ws.cell(row_i, 3).value}   {select_name_siz.siz_name}\n')
        else:
            size_not_found.append(f'{ws.cell(row_i, 3)}{row_i}')
    return select_name_siz, boo_size_rows


def process_workers(ws, row_i, select_subject, select_name_siz, month_cell, begin_date, end_date, full_provision):
    for i_div, item_subject in enumerate(select_subject):
        item_div = div_mod.Division.query.get(item_subject.id_division)
        for month in [1, 4, 7, 10]:
            ws.cell(3, i_div * 6 + month_cell[month]).value = item_div.division
        select_working = work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all()
        for item_working in select_working:
            process_worker(ws, row_i, item_working, select_name_siz, month_cell, begin_date, end_date, full_provision, i_div)


def process_worker(ws, row_i, item_working, select_name_siz, month_cell, begin_date, end_date, full_provision, i_div):
    fio = item_working.fio.split()
    fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    select_id_group = work_log.ActionWorking.get_group_siz_working(item_working)
    for item_group_siz in select_id_group:
        select_siz_in_group = siz_mod.SizInGroup.query.filter(and_(siz_mod.SizInGroup.id_group_siz == item_group_siz.id, siz_mod.SizInGroup.id_siz == select_name_siz.id)).all()
        for item_siz_in_group in select_siz_in_group:
            process_siz(ws, row_i, item_working, select_name_siz, item_siz_in_group, month_cell, begin_date, end_date, full_provision, i_div, fio_show)


def process_siz(ws, row_i, item_working, select_name_siz, item_siz_in_group, month_cell, begin_date, end_date, full_provision, i_div, fio_show):
    select_siz_in_ikar = ik_mod.InIkar.query.order_by(ik_mod.InIkar.date_is_used_ikar.desc()).filter(and_(ik_mod.InIkar.personnel_number == item_working.personnel_number, ik_mod.InIkar.id_all_siz == select_name_siz.id)).all()
    quantity_need = item_siz_in_group.quantity
    term = item_siz_in_group.term

    # Обрабатываем выданные СИЗ
    for item_siz_ikar in select_siz_in_ikar:
        date_ikar = item_siz_ikar.date_is_used_ikar

        # Рассчитываем следующую дату выдачи с учетом срока носки
        next_issue_date = add_months(date_ikar, term)

        # Если date_ikar сильно меньше текущей даты или begin_date, корректируем next_issue_date
        if add_months(next_issue_date, term * 3) < begin_date:
            next_issue_date = add_months(datetime.date.today(), full_provision)
            if begin_date < next_issue_date:
                 next_issue_date = add_months(datetime.date.today(), -term)

        # Если следующая дата выдачи раньше начала планируемого года, прибавляем term до выполнения условия
        while next_issue_date < begin_date:
            next_issue_date = add_months(next_issue_date, term)

        # Если следующая дата выдачи попадает в планируемый год, планируем выдачу
        if begin_date <= next_issue_date <= end_date:
            column = month_cell[next_issue_date.month] + i_div * 6
            if quantity_need - item_siz_ikar.quantity_ikar >= 0:
                quantity_need -= item_siz_ikar.quantity_ikar
                current_need = item_siz_ikar.quantity_ikar
            else:
                current_need = quantity_need
                quantity_need = 0
            ws = write_to_cell(ws, row_i, column, current_need, fio_show)
        else:
            # Если дата выдачи не попадает в планируемый год, уменьшаем потребность
            if quantity_need - item_siz_ikar.quantity_ikar >= 0:
                quantity_need -= item_siz_ikar.quantity_ikar
            else:
                quantity_need = 0

    # Если осталась потребность, планируем выдачу через full_provision месяцев
    if quantity_need > 0:
        # Устанавливаем дату получения недостающей СИЗ: текущая дата + full_provision месяцев
        issue_date = add_months(datetime.date.today(), full_provision)

        # Прибавляем срок носки (term) к дате получения
        issue_date_with_term = add_months(issue_date, item_siz_in_group.term)
        if begin_date < issue_date_with_term:
             issue_date_with_term = add_months(datetime.date.today(), -term)

        # Если следующая дата выдачи раньше начала планируемого года, прибавляем term до выполнения условия
        while issue_date_with_term < begin_date:
            issue_date_with_term = add_months(issue_date_with_term, term)

        # Проверяем, попадает ли дата с учетом срока носки в планируемый год
        if begin_date <= issue_date_with_term <= end_date:
            column = month_cell[issue_date_with_term.month] + i_div * 6
            ws = write_to_cell(ws, row_i, column, quantity_need, fio_show)


def process_size_rows(ws, row_i, select_subject, select_name_siz, month_cell, begin_date, end_date, full_provision):
    for row_size in range(row_i + 1, row_i + 100):
        if str(ws.cell(row_size, 4).value) == '#@' and row_size > row_i + 1:
            break
        cell_size = str(ws.cell(row_size, 5).value)
        for i_div, item_subject in enumerate(select_subject):
            item_div = div_mod.Division.query.get(item_subject.id_division)
            for month in [1, 4, 7, 10]:
                ws.cell(3, i_div * 6 + month_cell[month]).value = item_div.division
            select_working = work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all()
            for item_working in select_working:
                select_std_type_siz = siz_mod.STDTypeSize.query.get(select_name_siz.id_type_size)
                size_siz_working = work_log.ActionWorking.get_size_working_siz(item_working, select_std_type_siz)
                if size_siz_working == cell_size:
                    process_worker(ws, row_size, item_working, select_name_siz, month_cell, begin_date, end_date, full_provision, i_div)


def save_and_commit(wb, year, current_user):
    date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = f'Годовая заявка {current_user.login_user} {date_file} на {year}.xlsx'
    href = f'{basedir}/download/{name_file_excel}'
    wb.save(href)
    link_file = down_mod.LinkDownloads(name_file=name_file_excel, href_file=href, date_create=date_file_to_base, description='Информация по работникам', access_status=current_user.access_user)
    db.session.add(link_file)
    db.session.commit()


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)

def write_to_cell(ws, row_i, column, current_need, fio_show):
    if current_need > 0:
        if ws.cell(row_i, column).value:
            ws.cell(row_i, column).value = int(ws.cell(row_i, column).value) + current_need
        else:
            ws.cell(row_i, column).style = 'MyStyleXLS'
            ws.cell(row_i, column).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(row_i, column).value = current_need
        if ws.cell(row_i, column + 1).value:
            ws.cell(row_i, column + 1).value = f'{ws.cell(row_i, column + 1).value}, {fio_show}({current_need})'
        else:
            ws.cell(row_i, column + 1).style = 'MyStyleXLS'
            ws.cell(row_i, column + 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(row_i, column + 1).value = f'{fio_show}({current_need})'
    return ws
