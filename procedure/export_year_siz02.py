import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side
from collections import namedtuple
from datetime import datetime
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

progress_bar = 0

def progress(rows, index):
    global progress_bar
    progress_bar = round(100 / rows * index)


def year_siz_order(year_file, size_siz, year_rab, one_quarter_rab, full_provision, year):
    size_siz = int(size_siz)
    year_rab = int(year_rab)
    one_quarter_rab = int(one_quarter_rab)
    full_provision = int(full_provision)
    year = int(year)
    begin_date = datetime.date(year, 1, 1)
    end_date = datetime.date(year, 12, 31)
    #
    # xls = pd.ExcelFile(year_file)
    # xl = pd.read_excel(xls, sheet_name=0)

    info_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    info_file = info_file_to_base.replace(":", "-")
    this_name = 'Информация годовая заявка ' + current_user.login_user + ' ' + info_file + ' на ' + str(year) + '.txt'
    name_file_info = open(basedir + '/download/' + this_name, 'w')
    href_info = basedir + '/download/' + this_name

    wb = oxl.load_workbook(year_file)
    wb.guess_types = True
    ws = wb.active
    ws.title = 'Заявка СИЗ'
    xl_style = NamedStyle('MyStyle_frank')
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
    i = 0
    rows_size = namedtuple('rows', 'row_size name_siz row_begin row_end')
    file_siz_table = []
    boo = True
    try:
        for row_i in range(9, rows):
            if ws.cell(row_i, size_siz + 1).value and ws.cell(row_i, size_siz).value:
                name_siz = ws.cell(row_i, size_siz).value
                row_name = row_i
                row_begin = row_i
                row_end = row_i
                if row_i + 1 < rows - 1:
                    if ws.cell(row_i + 1, size_siz + 1).value is None:
                        row_begin = row_i + 1
                        for row_size in range(row_i + 1, rows):
                            if ws.cell(row_size, size_siz + 1).value:
                                row_end = row_size - 1
                                break
                    else:
                        row_begin = row_i
                        row_end = row_i
                info_siz_in_table = rows_size(row_name,
                                              name_siz,
                                              row_begin,
                                              row_end)
                file_siz_table.append(info_siz_in_table)
            i += 1
    except:
        name_file_info.write('error xls' + '\n')
        boo = False
    if boo:
        select_subject_div = subj_mod.SubjectDiv.query.\
            join(subj_mod.Subject, subj_mod.Subject.access_status == current_user.access_user).\
            filter(subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).all()
        count = subj_mod.SubjectDiv.query.\
            join(subj_mod.Subject, subj_mod.Subject.access_status == current_user.access_user).\
            filter(subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).count()
        this_step = 0
        for item_subj_div in select_subject_div:
            this_step += 1
            progress(count, this_step)
            select_working = work_mod.Working.query.\
                filter(work_mod.Working.id_division == item_subj_div.id_division).all()
            for item_working in select_working:
                print(item_working.fio)
                list_position_working = work_log.ActionWorking.get_position_working(item_working)
                for item_position in list_position_working:
                    if item_position.id_group_siz:
                        item_gender = work_mod.STDGender.query.filter_by(id=item_working.id_gender_working).first()
                        item_group_siz = siz_mod.GroupSiz.query.filter_by(id=item_position.id_group_siz).first()
                        if siz_mod.GroupSiz.query.\
                                filter(and_(siz_mod.GroupSiz.id_gender == item_gender.id,
                                            siz_mod.GroupSiz.name_group_siz == item_group_siz.name_group_siz)).first():
                            item_group_siz = siz_mod.GroupSiz.query.\
                                filter(and_(siz_mod.GroupSiz.id_gender == item_gender.id,
                                            siz_mod.GroupSiz.name_group_siz == item_group_siz.name_group_siz)).first()
                        if 'ИТР' in item_group_siz.name_group_siz:
                            boo_itr = True
                        else:
                            boo_itr = False

                        select_siz_in_group = siz_mod.SizInGroup.query.\
                            filter(siz_mod.SizInGroup.id_group_siz == item_group_siz.id).all()
                        for item_siz_in_group in select_siz_in_group:
                            type_size = siz_mod.STDTypeSize.query.\
                                join(siz_mod.AllSiz, siz_mod.AllSiz.id == item_siz_in_group.id_siz).\
                                filter(siz_mod.STDTypeSize.id == siz_mod.AllSiz.id_type_size).first()
                            term = item_siz_in_group.term
                            quantity_need = item_siz_in_group.quantity
                            if quantity_need > 1:
                                select_siz_in_ikar = ik_mod.InIkar.query. \
                                    order_by(ik_mod.InIkar.date_is_used_ikar.desc()). \
                                    filter(
                                    and_(ik_mod.InIkar.personnel_number_ikar == item_working.personnel_number_ikar,
                                         ik_mod.InIkar.id_all_siz == item_siz_in_group.id_siz)).all()
                            else:
                                select_siz_in_ikar = ik_mod.InIkar.query. \
                                    order_by(ik_mod.InIkar.date_is_used_ikar.desc()). \
                                    filter(and_(ik_mod.InIkar.personnel_number_ikar ==
                                                item_working.personnel_number_ikar,
                                                ik_mod.InIkar.id_all_siz == item_siz_in_group.id_siz)).\
                                    all()
                            show_size_working = work_log.ActionWorking.get_size_working_siz(item_working, type_size)
                            item_all_siz = siz_mod.AllSiz.query.filter_by(id=item_siz_in_group.id_siz).first()
                            one_quarter = 0
                            two_quarter = 0
                            three_quarter = 0
                            four_quarter = 0
                            if select_siz_in_ikar:
                                count_num = 0
                                count_this = quantity_need
                                for this_siz_ikar in select_siz_in_ikar:
                                    count_num += 1
                                    if count_this < count_num:
                                        break
                                    begin_date_subtract = add_months(begin_date, -term)
                                    next_date = this_siz_ikar.date_is_used_ikar
                                    if item_working.id == 493 and item_siz_in_group.id == 118:
                                        print(quantity_need, begin_date, next_date, begin_date_subtract, end_date, 1)
                                    while next_date < begin_date_subtract:
                                        next_date = add_months(next_date, term)
                                        if item_working.id == 493 and item_siz_in_group.id == 118:
                                            print(quantity_need, begin_date, next_date, begin_date_subtract, end_date, 13)
                                    # if next_date < begin_date:
                                    next_date = add_months(next_date, term)
                                    if end_date <= next_date:
                                        quantity_need -= this_siz_ikar.quantity_ikar
                                    if item_working.id == 493 and item_siz_in_group.id == 118:
                                        print(quantity_need, begin_date, next_date, begin_date_subtract, term, end_date, 2)
                                # print(item_siz_in_group.id, item_working.id)

        # разносим по кварталам то что необходимо в планируемый год
        #                         count_num = 0
                                if quantity_need > 0:
                                    # count_num += 1
                                    # if count_this < count_num:
                                    #     break
                                    for this_siz_ikar in select_siz_in_ikar:
                                        begin_date_subtract = add_months(begin_date, -term-1)
                                        next_date = add_months(this_siz_ikar.date_is_used_ikar, term)
                                        while next_date < begin_date_subtract:
                                            next_date = add_months(next_date, term)

                                        if item_working.id == 493 and item_siz_in_group.id == 118:
                                            print(quantity_need, begin_date, next_date, begin_date_subtract, term, 23)
                                        if begin_date <= next_date <= end_date:
                                            if datetime.date(year, 1, 1) <= next_date <= datetime.date(year, 3, 31):
                                                if quantity_need - this_siz_ikar.quantity_ikar >= 0:
                                                    quantity_need -= this_siz_ikar.quantity_ikar
                                                    one_quarter += this_siz_ikar.quantity_ikar
                                                else:
                                                    one_quarter += quantity_need
                                                    quantity_need = 0
                                            if datetime.date(year, 4, 1) <= next_date <= datetime.date(year, 6, 30):
                                                if quantity_need - this_siz_ikar.quantity_ikar >= 0:
                                                    quantity_need -= this_siz_ikar.quantity_ikar
                                                    two_quarter += this_siz_ikar.quantity_ikar
                                                else:
                                                    two_quarter += quantity_need
                                                    quantity_need = 0
                                            if datetime.date(year, 7, 1) <= next_date <= datetime.date(year, 9, 30):
                                                if quantity_need - this_siz_ikar.quantity_ikar >= 0:
                                                    quantity_need -= this_siz_ikar.quantity_ikar
                                                    three_quarter += this_siz_ikar.quantity_ikar
                                                else:
                                                    three_quarter += quantity_need
                                                    quantity_need = 0
                                            if datetime.date(year, 10, 1) <= next_date <= datetime.date(year, 12, 31):
                                                if quantity_need - this_siz_ikar.quantity_ikar >= 0:
                                                    quantity_need -= this_siz_ikar.quantity_ikar
                                                    four_quarter += this_siz_ikar.quantity_ikar
                                                else:
                                                    four_quarter += quantity_need
                                                    quantity_need = 0
                            if 0 < full_provision <= 12 and quantity_need > 0:
                                begin_date_subtract = add_months(begin_date, -term-1)
                                next_date = add_months(datetime.date.today(), full_provision)

                                if item_working.id == 493 and item_siz_in_group.id == 118:
                                    print(quantity_need, begin_date, next_date, begin_date_subtract, end_date, 3)

                                while next_date < begin_date_subtract:
                                    next_date = add_months(next_date, term)
                                next_date = add_months(next_date, term)

                                if item_working.id == 493 and item_siz_in_group.id == 118:
                                    print(quantity_need, begin_date, next_date, begin_date_subtract, end_date, 4)

                                if end_date < next_date:
                                    quantity_need = 0

                                if datetime.date(year, 1, 1) <= next_date <= datetime.date(year, 3, 31):
                                    one_quarter += quantity_need
                                    quantity_need = 0
                                if datetime.date(year, 4, 1) <= next_date <= datetime.date(year, 6, 30):
                                    two_quarter += quantity_need
                                    quantity_need = 0
                                if datetime.date(year, 7, 1) <= next_date <= datetime.date(year, 9, 30):
                                    three_quarter += quantity_need
                                    quantity_need = 0
                                if datetime.date(year, 10, 1) <= next_date <= datetime.date(year, 12, 31):
                                    four_quarter += quantity_need
                                    quantity_need = 0
        # добавляем остатки от необходимого в первый квартал
                                if item_working.id == 493 and item_siz_in_group.id == 118:
                                    print(quantity_need, begin_date, next_date, begin_date_subtract, end_date, 5)
                            if quantity_need > 0:
                                one_quarter += quantity_need
                            all_quarter = one_quarter + two_quarter + three_quarter + four_quarter
                            len_dict = len(file_siz_table)
                            base_name_siz = item_all_siz.name_to_order
                            if all_quarter > 0:
                                # if item_working.id == 883 and item_siz_in_group.id_siz == 45:
                                if base_name_siz:
                                    boo_name_siz = False
                                    for item_dict in range(len_dict):
                                        file_name_siz = file_siz_table[item_dict].name_siz
                                        if file_name_siz.lower().strip() == base_name_siz.lower().strip():
                                            boo_name_siz = True
                                            boo_size = False
                                            if show_size_working == 'нет':
                                                size_row_name = file_siz_table[item_dict].row_size

                                                write_quantity_need(ws, boo_itr, size_row_name,
                                                                    year_rab, all_quarter,
                                                                    one_quarter_rab, one_quarter,
                                                                    two_quarter, three_quarter,
                                                                    four_quarter, item_working, item_siz_in_group)
                                                boo_size = True
                                            for size_row in range(file_siz_table[item_dict].row_begin,
                                                                  file_siz_table[item_dict].row_end + 1):
                                                file_size_siz = str(ws.cell(size_row, size_siz).value)
                                                seq = difflib.SequenceMatcher(a=file_size_siz.lower(),
                                                                              b=show_size_working.lower())
                                                if seq.ratio() == 1 and boo_size is False:
                                                    write_quantity_need(ws, boo_itr, size_row,
                                                                        year_rab, all_quarter,
                                                                        one_quarter_rab, one_quarter,
                                                                        two_quarter, three_quarter,
                                                                        four_quarter, item_working, item_siz_in_group)
                                                    boo_size = True
                                                    break
                                            if boo_size is False:
                                                name_file_info.write(file_name_siz + ' ' + show_size_working + ' ' +
                                                                     str(item_working.id) + '\n')

                                    if boo_name_siz is False:
                                        name_file_info.write(item_all_siz.siz_name + item_all_siz.name_to_order +
                                                             ' Сиз нихрена не нашлась в файле-----------------' +
                                                             '\n')
                                    else:
                                        name_file_info.write(item_all_siz.siz_name + ' no name to order' + '\n')

        date_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
        date_file = date_file_to_base.replace(":", "-")
        name_file_excel = 'Годовая заявка ' + current_user.login_user + ' ' + date_file + ' на ' + str(year) + '.xlsx'
        href = basedir + '/download/' + name_file_excel
        wb.save(href)

        link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                           href_file=href,
                                           date_create=date_file_to_base,
                                           description='Информация по работникам',
                                           access_status=current_user.access_user)

        db.session.add(link_file)
        db.session.commit()

    name_file_info.close()

    link_file = down_mod.LinkDownloads(name_file=this_name,
                                       href_file=href_info,
                                       date_create=info_file_to_base,
                                       description='Информация по ошибкам',
                                       access_status=current_user.access_user)
    db.session.add(link_file)
    db.session.commit()

    global progress_bar
    progress_bar = 100
    return False


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)


def write_quantity_need(ws, boo_itr, row, year_rab, all_quarter, one_quarter_rab, one_quarter,
                        two_quarter, three_quarter, four_quarter, item_working, item_siz_in_group):
    if boo_itr:
        add_col_itr = 0
    else:
        add_col_itr = 0
        value_file = ws.cell(row, year_rab + add_col_itr).value
        try:
            value_file = int(value_file) + all_quarter
        except:
            value_file = all_quarter

        ws.cell(row, year_rab + add_col_itr).value = value_file
        ws.cell(row, year_rab + add_col_itr).style = 'MyStyle_frank'
        ws.cell(row, year_rab + add_col_itr).alignment = \
            Alignment(horizontal='center',
                      vertical='center',
                      wrap_text=True)
    value_fio = ws.cell(row, year_rab + add_col_itr + 26).value
    if value_fio is None:
        value_fio = item_working.fio + '(' + str(all_quarter) + '), '
    else:
        value_fio = value_fio + item_working.fio + '(' + str(all_quarter) + '), '
    ws.cell(row, year_rab + add_col_itr + 26).value = value_fio
    ws.cell(row, year_rab + add_col_itr + 26).style = 'MyStyle_frank'
    ws.cell(row, year_rab + add_col_itr + 26).alignment = \
        Alignment(horizontal='center',
                  vertical='center',
                  wrap_text=True)
    list_quarter = (0, one_quarter, two_quarter, three_quarter, four_quarter)
    for quarter in range(1, 5):
        add_col_quarter = (quarter-1)
        value_file = ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter).value
        try:
            if quarter == 1 and one_quarter > 0:
                value_file = int(value_file) + one_quarter
            elif quarter == 2 and two_quarter > 0:
                value_file = int(value_file) + two_quarter
            elif quarter == 3 and three_quarter > 0:
                value_file = int(value_file) + three_quarter
            elif quarter == 4 and four_quarter > 0:
                value_file = int(value_file) + four_quarter
        except:
            if quarter == 1 and one_quarter > 0:
                value_file = one_quarter
            elif quarter == 2 and two_quarter > 0:
                value_file = two_quarter
            elif quarter == 3 and three_quarter > 0:
                value_file = three_quarter
            elif quarter == 4 and four_quarter > 0:
                value_file = four_quarter
        ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter).value = value_file
        ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter).style = 'MyStyle_frank'
        ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter).alignment = \
            Alignment(horizontal='center',
                      vertical='center',
                      wrap_text=True)
        if list_quarter[quarter] > 0:
            value_fio = ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter + 26).value
            if value_fio is None:
                value_fio = item_working.fio + '(' + str(list_quarter[quarter]) + '), '
            else:
                value_fio = value_fio + item_working.fio + '(' + str(list_quarter[quarter]) + '), '
            ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter+26).value = value_fio
            ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter+26).style = 'MyStyle_frank'
            ws.cell(row, one_quarter_rab + add_col_itr + add_col_quarter+26).alignment = \
                Alignment(horizontal='center',
                          vertical='center',
                          wrap_text=True)
    return
