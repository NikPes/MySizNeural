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
    month_cell = {1: 10,
                  2: 12,
                  3: 14,
                  4: 83,
                  5: 85,
                  6: 87,
                  7: 156,
                  8: 158,
                  9: 160,
                  10: 229,
                  11: 231,
                  12: 233}
    # month_cell = {1: 10,
    #               2: 12,
    #               3: 14,
    #               4: 41,
    #               5: 43,
    #               6: 45,
    #               7: 72,
    #               8: 74,
    #               9: 76,
    #               10: 103,
    #               11: 105,
    #               12: 107}

    info_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    info_file = info_file_to_base.replace(":", "-")
    this_name = 'Информация годовая заявка ' + current_user.login_user + ' ' + info_file + ' на ' + str(year) + '.txt'
    name_file_info = open(basedir + '/download/' + this_name, 'w')
    href_info = basedir + '/download/' + this_name

    wb = oxl.load_workbook(year_file)
    wb.guess_types = True
    ws = wb.active
    xl_style = NamedStyle('MyStyleXLS')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=11,
                         bold=True,
                         italic=False,
                         # vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style.border = Border(left=Side(style='thin'),
                             right=Side(style='thin'),
                             top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style)

    rows = ws.max_row
    size_not_found = []
    select_subject = subj_mod.SubjectDiv.query.\
        join(subj_mod.Subject, subj_mod.Subject.access_status == current_user.access_user).\
        filter(subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).all()
    for row_i in range(1, rows):
        select_name_siz = False
        if str(ws.cell(row_i, 4).value) == '#@' and str(ws.cell(row_i + 1, 4).value) != '#@':
            boo_size_rows = True
            if siz_mod.AllSiz.query.filter_by(name_to_order=str(ws.cell(row_i + 1, 4).value)).first():
                select_name_siz = siz_mod.AllSiz.query.filter_by(name_to_order=str(ws.cell(row_i + 1, 4).value)).first()
                name_file_info.write('ок xls' + str(ws.cell(row_i + 1, 4).value) + '   ' + select_name_siz.siz_name + '\n')
            else:
                # name_file_info.write('error xls' + str(ws.cell(row_i, 3).value) + '\n')
                size_not_found.append(str(ws.cell(row_i + 1, 4).value) + str(row_i))
        else:
            boo_size_rows = False
            if siz_mod.AllSiz.query.filter_by(name_to_order=str(ws.cell(row_i, 3).value)).first():
                select_name_siz = siz_mod.AllSiz.query.filter_by(name_to_order=str(ws.cell(row_i, 3).value)).first()
                name_file_info.write('ок xls' + str(ws.cell(row_i, 3).value) + '   ' + select_name_siz.siz_name + '\n')
            else:
                # name_file_info.write('error xls' + str(ws.cell(row_i, 3).value) + '\n')
                size_not_found.append(str(ws.cell(row_i, 3)) + str(row_i))
        if str(ws.cell(row_i, 4).value) == '#@' and str(ws.cell(row_i + 1, 4).value) == '#@':
            boo_size_rows = False

        if select_name_siz and boo_size_rows is False:
            i_div = 0
            for item_subject in select_subject:
                item_div = div_mod.Division.query.get(item_subject.id_division)
                ws.cell(3, i_div * 6 + month_cell[1]).value = item_div.division
                ws.cell(3, i_div * 6 + month_cell[4]).value = item_div.division
                ws.cell(3, i_div * 6 + month_cell[7]).value = item_div.division
                ws.cell(3, i_div * 6 + month_cell[10]).value = item_div.division
                if work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all():
                    select_working = work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all()
                    for item_working in select_working:
                        fio = item_working.fio.split()
                        fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
                        select_id_group = work_log.ActionWorking.get_group_siz_working(item_working)

                        for item_group_siz in select_id_group:
                            if siz_mod.SizInGroup.query.filter(siz_mod.SizInGroup.id_group_siz ==
                                                               item_group_siz.id).all():
                                select_siz_in_group = siz_mod.SizInGroup.query. \
                                    filter(and_(siz_mod.SizInGroup.id_group_siz == item_group_siz.id,
                                                siz_mod.SizInGroup.id_siz == select_name_siz.id)).all()
                                for item_siz_in_group in select_siz_in_group:
                                    # select_siz = siz_mod.AllSiz.query.get(item_siz_in_group.id_siz)
                                    select_siz_in_ikar = ik_mod.InIkar.query. \
                                        order_by(ik_mod.InIkar.date_is_used_ikar.desc()). \
                                        filter(and_(
                                        ik_mod.InIkar.personnel_number == item_working.personnel_number,
                                        ik_mod.InIkar.id_all_siz == select_name_siz.id)).all()
                                    quantity_need = item_siz_in_group.quantity
                                    current_need = quantity_need
                                    if select_siz_in_ikar:
                                        for item_siz_ikar in select_siz_in_ikar:
                                            date_ikar = item_siz_ikar.date_is_used_ikar
                                            column = month_cell[date_ikar.month] + i_div * 6

                                            while date_ikar < begin_date or date_ikar.year == begin_date.year-2:
                                                date_ikar = add_months(date_ikar, item_siz_in_group.term)

                                            if begin_date < date_ikar < end_date:
                                                if quantity_need - item_siz_ikar.quantity_ikar >= 0:
                                                    quantity_need -= item_siz_ikar.quantity_ikar
                                                    current_need = item_siz_ikar.quantity_ikar
                                                else:
                                                    current_need = quantity_need
                                                    quantity_need = 0

                                                ws = write_to_cell(ws=ws,
                                                                   row_i=row_i,
                                                                   column=column,
                                                                   current_need=current_need,
                                                                   fio_show=fio_show)
                                            else:
                                                if quantity_need - item_siz_ikar.quantity_ikar >= 0:
                                                    quantity_need -= item_siz_ikar.quantity_ikar
                                                else:
                                                    quantity_need = 0
                                    if quantity_need > 0:
                                        column = month_cell[full_provision] + i_div * 6
                                        ws = write_to_cell(ws=ws,
                                                           row_i=row_i,
                                                           column=column,
                                                           current_need=quantity_need,
                                                           fio_show=fio_show)

                i_div += 1

        if select_name_siz and boo_size_rows:
            for row_size in range(row_i + 1, row_i + 100):
                if str(ws.cell(row_size, 4).value) == '#@' and row_size > row_i + 1:
                    break
                cell_size = str(ws.cell(row_size, 5).value)
                i_div = 0
                for item_subject in select_subject:
                    item_div = div_mod.Division.query.get(item_subject.id_division)
                    ws.cell(3, i_div * 6 + month_cell[1]).value = item_div.division
                    ws.cell(3, i_div * 6 + month_cell[4]).value = item_div.division
                    ws.cell(3, i_div * 6 + month_cell[7]).value = item_div.division
                    ws.cell(3, i_div * 6 + month_cell[10]).value = item_div.division
                    if work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all():
                        select_working = work_mod.Working.query.filter(work_mod.Working.id_division == item_div.id).all()

                        for item_working in select_working:
                            select_std_type_siz = siz_mod.STDTypeSize.query.get(select_name_siz.id_type_size)
                            size_siz_working = work_log.ActionWorking.get_size_working_siz(item_working,
                                                                                           select_std_type_siz)

                            if size_siz_working == cell_size:
                                fio = item_working.fio.split()
                                fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
                                select_id_group = work_log.ActionWorking.get_group_siz_working(item_working)
                                for item_group_siz in select_id_group:
                                    if siz_mod.SizInGroup.query.filter(siz_mod.SizInGroup.id_group_siz ==
                                                                       item_group_siz.id).all():
                                        select_siz_in_group = siz_mod.SizInGroup.query.\
                                            filter(and_(siz_mod.SizInGroup.id_group_siz == item_group_siz.id,
                                                        siz_mod.SizInGroup.id_siz == select_name_siz.id)).all()
                                        for item_siz_in_group in select_siz_in_group:
                                            # select_siz = siz_mod.AllSiz.query.get(item_siz_in_group.id_siz)
                                            select_siz_in_ikar = ik_mod.InIkar.query. \
                                                    order_by(ik_mod.InIkar.date_is_used_ikar.desc()). \
                                                filter(and_(ik_mod.InIkar.personnel_number == item_working.personnel_number,
                                                            ik_mod.InIkar.id_all_siz == select_name_siz.id)).all()
                                            quantity_need = item_siz_in_group.quantity
                                            current_need = quantity_need
                                            if select_siz_in_ikar:
                                                for item_siz_ikar in select_siz_in_ikar:
                                                    date_ikar = item_siz_ikar.date_is_used_ikar
                                                    column = month_cell[date_ikar.month] + i_div * 6

                                                    while date_ikar < begin_date or date_ikar.year == begin_date.year-2:
                                                        date_ikar = add_months(date_ikar, item_siz_in_group.term)

                                                    if begin_date < date_ikar < end_date:
                                                        if quantity_need - item_siz_ikar.quantity_ikar >= 0:
                                                            quantity_need -= item_siz_ikar.quantity_ikar
                                                            current_need = item_siz_ikar.quantity_ikar
                                                        else:
                                                            current_need = quantity_need
                                                            quantity_need = 0

                                                        ws = write_to_cell(ws=ws,
                                                                           row_i=row_size,
                                                                           column=column,
                                                                           current_need=current_need,
                                                                           fio_show=fio_show)
                                                    else:
                                                        if quantity_need - item_siz_ikar.quantity_ikar >= 0:
                                                            quantity_need -= item_siz_ikar.quantity_ikar
                                                        else:
                                                            quantity_need = 0
                                            # if quantity_need > 0:
                                            #     column = month_cell[full_provision] + i_div * 6
                                            #     ws = write_to_cell(ws=ws,
                                            #                        row_i=row_size,
                                            #                        column=column,
                                            #                        current_need=quantity_need,
                                            #                        fio_show=fio_show)

                    i_div += 1
    time.sleep(5)
    name_file_info.close()


    date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = 'Годовая заявка ' + current_user.login_user + ' ' + date_file + ' на ' + str(year) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Информация по работникам',
                                       access_status=current_user.access_user)

    # date_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    # date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    # name_file_excel = 'Годовая заявка ' + current_user.login_user + ' ' + date_file + ' на ' + str(year) + '.xlsx'
    # href = basedir + '/download/' + name_file_excel
    # wb.save(href)
    #
    # link_file = down_mod.LinkDownloads(name_file=name_file_excel,
    #                                    href_file=href,
    #                                    date_create=date_file_to_base,
    #                                    description='Информация по работникам',
    #                                    access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)


def write_to_cell(ws, row_i, column, current_need, fio_show):
    # print(row_i, column)
    if current_need > 0:
        if ws.cell(row_i, column).value:
            ws.cell(row_i, column).value = int(
                ws.cell(row_i, column).value) + current_need
        else:
            ws.cell(row_i, column).style = 'MyStyleXLS'
            ws.cell(row_i, column).alignment = \
                Alignment(horizontal='center',
                          vertical='center',
                          wrap_text=True)
            ws.cell(row_i,
                    column).value = current_need
        if ws.cell(row_i, column + 1).value:
            ws.cell(row_i, column + 1).value = \
                str(ws.cell(row_i, column + 1).value) + ', ' + fio_show + '(' + str(current_need) + ')'
        else:
            ws.cell(row_i, column + 1).style = 'MyStyleXLS'
            ws.cell(row_i, column + 1).alignment = \
                Alignment(horizontal='center',
                          vertical='center',
                          wrap_text=True)
            ws.cell(row_i, column + 1).value = fio_show + '(' + str(current_need) + ')'
    return ws
