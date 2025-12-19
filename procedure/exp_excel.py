import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side, PatternFill, Color
from openpyxl.utils import get_column_letter
from flask_login import current_user
import datetime
import calendar
from sqlalchemy import or_, and_
import math

from app import db
from config import basedir
import models.division_models as div_mod
import models.working_models as work_mod
import models.in_ikar_models as in_ikar_mod
import logic_models.working_logic as work_log
import models.group_siz_models as siz_mod
import models.subject_models as subj_mod
import models.neural_models as neural_mod
import models.downloads_models as down_mod

progress_excel = 0


def progress(rows, index):
    global progress_excel
    progress_excel = round(100 / rows * index)


def export_presence_siz(user):
    global progress_excel
    current_now_date = datetime.datetime.now().date()
    wb = oxl.Workbook()
    xl_style = NamedStyle('MyStyle')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=10,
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
    index_shell = 0
    this_progress = 0
    if user.status_user == 'root':
        select_working = work_mod.Working.query.all()
        subject = 'БРНУ'
    else:
        select_working = work_mod.Working.query. \
            join(div_mod.Division, work_mod.Working.id_division == div_mod.Division.id). \
            filter(or_(div_mod.Division.access_status == user.access_user,
                       div_mod.Division.access_status == 'all')). \
            all()
        select_subject = subj_mod.Subject.query.filter_by(access_status=user.access_user).first()
        subject = select_subject.name_subject
    list_id_group_siz = []
    all_gender = work_mod.STDGender.query.filter_by(gender='всем').first()
    for item_work in select_working:
        select_position_working = work_log.ActionWorking.get_position_working(item_work)
        for item_position in select_position_working:
            if item_position.id_group_siz is not None:
                group_siz = siz_mod.GroupSiz.query.filter_by(id=item_position.id_group_siz).first()
                this_group_siz = siz_mod.GroupSiz.query. \
                    filter(and_(or_(siz_mod.GroupSiz.id_gender == item_work.id_gender_working,
                                    siz_mod.GroupSiz.id_gender == all_gender.id),
                                siz_mod.GroupSiz.name_group_siz == group_siz.name_group_siz)). \
                    first()
                if this_group_siz is not None and this_group_siz.id not in list_id_group_siz:
                    list_id_group_siz.append(int(this_group_siz.id))
    list_id_group_siz.sort()
    num_pp = 0
    num_working = 0
    ws = create_title(wb, index_shell, subject[0:24])
    for item_list_id_group_siz in list_id_group_siz:
        this_progress += 1
        progress(len(list_id_group_siz), this_progress)
        item_group = siz_mod.GroupSiz.query.filter_by(id=item_list_id_group_siz).first()
        gender = work_mod.STDGender.query.filter_by(id=item_group.id_gender).first()
        # ws = create_title(wb, index_shell, '('+gender.gender+')'+item_group.name_group_siz[0:24])
        boo = False
        if user.status_user == 'root':
            select_working = work_mod.Working.query. \
                filter(work_mod.Working.id_gender_working == item_group.id_gender). \
                join(siz_mod.GroupSiz, siz_mod.GroupSiz.name_group_siz == item_group.name_group_siz). \
                join(div_mod.AllPosition, div_mod.AllPosition.id_group_siz == siz_mod.GroupSiz.id). \
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
                filter(work_mod.Working.id == work_mod.WorkingPosition.id_working). \
                all()
        else:
            select_working = work_mod.Working.query. \
                join(div_mod.Division, work_mod.Working.id_division == div_mod.Division.id). \
                filter(and_(or_(div_mod.Division.access_status == user.access_user,
                                div_mod.Division.access_status == 'all'),
                            work_mod.Working.id_gender_working == item_group.id_gender)). \
                join(siz_mod.GroupSiz, siz_mod.GroupSiz.name_group_siz == item_group.name_group_siz). \
                join(div_mod.AllPosition, div_mod.AllPosition.id_group_siz == siz_mod.GroupSiz.id). \
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
                filter(work_mod.Working.id == work_mod.WorkingPosition.id_working). \
                all()
        boo_fill = True
        # num_pp = 0
        for item_working in select_working:
            num_working += 1
            if boo_fill:
                boo_fill = False
                my_fill = PatternFill(patternType='solid',
                                      fill_type='solid',
                                      fgColor=Color('00c6e2ff'))
            else:
                boo_fill = True
                my_fill = PatternFill(patternType='solid',
                                      fill_type='solid',
                                      fgColor=Color('0096ebd7'))

            select_siz_in_group = siz_mod.AllSiz.query. \
                join(siz_mod.SizInGroup, siz_mod.SizInGroup.id_group_siz == item_group.id). \
                join(siz_mod.GroupSiz, siz_mod.AllSiz.id == siz_mod.SizInGroup.id_siz).all()

            for item_siz_in_group in select_siz_in_group:
                # select_siz_in_ikar = in_ikar_mod.InIkar.query.order_by(in_ikar_mod.InIkar.date_is_used_ikar.asc()). \
                #     filter(and_(in_ikar_mod.InIkar.personnel_number == item_working.personnel_number,
                #                 in_ikar_mod.InIkar.id_all_siz == item_siz_in_group.id)).all()
                #
                # if item_working.fio == "Песков Николай Сергеевич":
                #     print(item_siz_in_group.id)

                select_siz_in_ikar = select_siz_ikar(this_siz_in_group=item_siz_in_group.id,
                                                     current_work=item_working.personnel_number)
                # select_siz_in_ikar = in_ikar_mod.InIkar.query. \
                #     join(siz_mod.GroupSizToReplace,
                #          siz_mod.GroupSizToReplace.id_siz == item_siz_in_group.id, isouter=True).\
                #     join(siz_mod.ReplacementSiz,
                #          siz_mod.ReplacementSiz.id_group_siz_replace == siz_mod.GroupSizToReplace.id, isouter=True). \
                #     filter(and_(in_ikar_mod.InIkar.personnel_number == item_working.personnel_number,
                #                 or_(in_ikar_mod.InIkar.id_all_siz == item_siz_in_group.id,
                #                     in_ikar_mod.InIkar.id_all_siz == siz_mod.ReplacementSiz.id_siz))).\
                #     order_by(in_ikar_mod.InIkar.date_is_used_ikar.asc()). \
                #     all()

                # select_siz_in_ikar = in_ikar_mod.InIkar.query.order_by(in_ikar_mod.InIkar.date_is_used_ikar.asc()). \
                #     join(siz_mod.GroupSizToReplace,
                #          siz_mod.GroupSizToReplace.id_siz == item_siz_in_group.id).\
                #     join(siz_mod.ReplacementSiz,
                #          siz_mod.ReplacementSiz.id_group_siz_replace == siz_mod.GroupSizToReplace.id). \
                #     filter(and_(in_ikar_mod.InIkar.personnel_number == item_working.personnel_number,
                #                 or_(in_ikar_mod.InIkar.id_all_siz == item_siz_in_group.id,
                #                     in_ikar_mod.InIkar.id_all_siz == siz_mod.ReplacementSiz.id_siz))).all()
                # if item_working.fio == "Песков Николай Сергеевич":
                #     print(siz_mod.AllSiz.query.get(item_siz_in_group.id))
                #     for item_in_ikar in select_siz_in_ikar:
                #         print(item_working.fio, siz_mod.AllSiz.query.get(item_in_ikar.id_all_siz))

                data_in_ikar = {}
                quantity_siz_in_ikar = 0
                for item_in_ikar in select_siz_in_ikar:
                    for nums in range(0, item_in_ikar.quantity_ikar, 1):
                        quantity_siz_in_ikar += 1
                        data_in_ikar[quantity_siz_in_ikar] = item_in_ikar

                current_siz_in_group = siz_mod.SizInGroup.query. \
                    filter(and_(siz_mod.SizInGroup.id_group_siz == item_group.id,
                                siz_mod.SizInGroup.id_siz == item_siz_in_group.id)).first()

                quantity_siz_in_group = current_siz_in_group.quantity
                for one_quantity_siz_in_group in range(0, quantity_siz_in_group, 1):
                    num_pp += 1
                    ws.cell(num_pp + 3, 1).style = 'MyStyle'
                    ws.cell(num_pp + 3, 1).fill = my_fill
                    ws.cell(num_pp + 3, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(num_pp + 3, 1).value = num_working
                    ws.cell(num_pp + 3, 2).style = 'MyStyle'
                    ws.cell(num_pp + 3, 2).fill = my_fill
                    ws.cell(num_pp + 3, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    # fio = item_working.fio.split()
                    # w_fio = f'{fio[0]} {fio[1][0]}.{fio[2][0]}.'
                    ws.cell(num_pp + 3, 2).value = item_working.fio
                    ws.cell(num_pp + 3, 3).style = 'MyStyle'
                    ws.cell(num_pp + 3, 3).fill = my_fill
                    ws.cell(num_pp + 3, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(num_pp + 3, 5).style = 'MyStyle'
                    ws.cell(num_pp + 3, 5).fill = my_fill
                    ws.cell(num_pp + 3, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(num_pp + 3, 4).style = 'MyStyle'
                    ws.cell(num_pp + 3, 4).fill = my_fill
                    ws.cell(num_pp + 3, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

                    position = work_log.ActionWorking.get_position_working(item_working, 'Основная')
                    if position:
                        show_position = position.position
                    else:
                        show_position = 'Не назначено'

                    ws.cell(num_pp + 3, 3).value = show_position

                    if div_mod.Division.query.filter_by(id=item_working.id_division).first():
                        division = div_mod.Division.query.filter_by(id=item_working.id_division).first()
                        ws.cell(num_pp + 3, 5).value = division.division
                        if subj_mod.SubjectDiv.query.filter_by(id_division=division.id).first():
                            subj_div = subj_mod.SubjectDiv.query.filter_by(id_division=division.id).first()
                            subj = subj_mod.Subject.query.filter_by(id=subj_div.id_subject).first()
                            ws.cell(num_pp + 3, 4).value = subj.name_subject

                    siz = siz_mod.AllSiz.query.filter_by(id=current_siz_in_group.id_siz).first()
                    type_siz = siz_mod.STDTypeSize.query.filter_by(id=siz.id_type_size).first()
                    ws.cell(num_pp + 3, 6).style = 'MyStyle'
                    ws.cell(num_pp + 3, 6).fill = my_fill
                    ws.cell(num_pp + 3, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

                    show_size_working = work_log.ActionWorking.get_size_working_siz(item_working, type_siz)
                    if show_size_working is None:
                        show_size_working = '-'

                    ws.cell(num_pp + 3, 6).value = show_size_working

                    ws.cell(num_pp + 3, 7).style = 'MyStyle'
                    ws.cell(num_pp + 3, 7).fill = my_fill
                    ws.cell(num_pp + 3, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(num_pp + 3, 7).value = current_siz_in_group.order_get
                    ws.cell(num_pp + 3, 8).style = 'MyStyle'
                    ws.cell(num_pp + 3, 8).fill = my_fill
                    ws.cell(num_pp + 3, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(num_pp + 3, 8).value = current_siz_in_group.paragraph
                    siz = siz_mod.AllSiz.query.filter_by(id=current_siz_in_group.id_siz).first()
                    ws.cell(num_pp + 3, 9).style = 'MyStyle'
                    ws.cell(num_pp + 3, 9).fill = my_fill
                    ws.cell(num_pp + 3, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                    ws.cell(num_pp + 3, 9).value = siz.siz_name
                    ws.cell(num_pp + 3, 10).style = 'MyStyle'
                    ws.cell(num_pp + 3, 10).fill = my_fill
                    ws.cell(num_pp + 3, 10).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 10).value = siz.ott
                    ws.cell(num_pp + 3, 11).style = 'MyStyle'
                    ws.cell(num_pp + 3, 11).fill = my_fill
                    ws.cell(num_pp + 3, 11).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 11).value = siz.price
                    ws.cell(num_pp + 3, 12).style = 'MyStyle'
                    ws.cell(num_pp + 3, 12).fill = my_fill
                    ws.cell(num_pp + 3, 12).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    if siz_mod.STDType.query.filter_by(id=siz.id_type).first():
                        types = siz_mod.STDType.query.filter_by(id=siz.id_type).first()
                        ws.cell(num_pp + 3, 12).value = types.type
                    ws.cell(num_pp + 3, 13).style = 'MyStyle'
                    ws.cell(num_pp + 3, 13).fill = my_fill
                    ws.cell(num_pp + 3, 13).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 13).value = 1
                    ws.cell(num_pp + 3, 14).style = 'MyStyle'
                    ws.cell(num_pp + 3, 14).fill = my_fill
                    ws.cell(num_pp + 3, 14).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 14).value = current_siz_in_group.term
                    ws.cell(num_pp + 3, 15).style = 'MyStyle'
                    ws.cell(num_pp + 3, 15).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 16).style = 'MyStyle'
                    ws.cell(num_pp + 3, 16).number_format = 'YYYY MMM DD'
                    ws.cell(num_pp + 3, 16).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 18).style = 'MyStyle'
                    ws.cell(num_pp + 3, 18).number_format = 'YYYY MMM DD'
                    ws.cell(num_pp + 3, 18).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 26).style = 'MyStyle'
                    ws.cell(num_pp + 3, 26).fill = my_fill
                    ws.cell(num_pp + 3, 26).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    # fio = item_working.fio.split()
                    # w_fio = f'{fio[0]} {fio[1][0]}.{fio[2][0]}.'
                    ws.cell(num_pp + 3, 26).value = item_working.fio + ', ' + show_position + ', ' + \
                                                    item_working.personnel_number

                    ws.cell(num_pp + 3, 27).style = 'MyStyle'
                    ws.cell(num_pp + 3, 27).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.column_dimensions['AA'].width = float(30 * 4.05)
                    if quantity_siz_in_ikar > 0:
                        ikar = data_in_ikar[quantity_siz_in_ikar]
                        data_go = add_months(ikar.date_is_used_ikar, int(current_siz_in_group.term))
                        if current_now_date < data_go:
                            ws.cell(num_pp + 3, 16).value = ikar.date_is_used_ikar.strftime("%d.%m.%Y")
                            ws.cell(num_pp + 3, 18).value = data_go.strftime("%d.%m.%Y")
                            ws.cell(num_pp + 3, 15).value = 1
                        else:
                            ws.cell(num_pp + 3, 16).value = ikar.date_is_used_ikar.strftime("%d.%m.%Y")
                            ws.cell(num_pp + 3, 18).value = '31.12.1900'
                            ws.cell(num_pp + 3, 15).value = 0
                        ws.cell(num_pp + 3, 27).style = 'MyStyle'
                        ws.cell(num_pp + 3, 27).value = ikar.siz_name_ikar

                        quantity_siz_in_ikar -= 1
                    else:
                        ws.cell(num_pp + 3, 15).value = 0

                    ws.cell(num_pp + 3, 17).style = 'MyStyle'
                    ws.cell(num_pp + 3, 17).alignment = Alignment(horizontal='center', vertical='center',
                                                                  wrap_text=True)
                    ws.cell(num_pp + 3, 17).value = '=M' + str(num_pp + 3) + '-O' + str(num_pp + 3)

            select_no_recognize_siz = in_ikar_mod.InIkar.query. \
                filter(and_(in_ikar_mod.InIkar.id_all_siz == None,
                            in_ikar_mod.InIkar.personnel_number == item_working.personnel_number)).all()
            for siz_none in select_no_recognize_siz:
                num_pp += 1
                ws.cell(num_pp + 3, 9).style = 'MyStyle'
                ws.cell(num_pp + 3, 9).fill = my_fill
                ws.cell(num_pp + 3, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                ws.cell(num_pp + 3, 9).value = siz_none.siz_name_ikar
                ws.cell(num_pp + 3, 15).style = 'MyStyle'
                ws.cell(num_pp + 3, 15).alignment = Alignment(horizontal='center', vertical='center',
                                                              wrap_text=True)
                ws.cell(num_pp + 3, 15).value = siz_none.quantity_ikar
                ws.cell(num_pp + 3, 16).value = siz_none.date_is_used_ikar.strftime("%d.%m.%Y")
                ws.cell(num_pp + 3, 16).style = 'MyStyle'
                ws.cell(num_pp + 3, 16).number_format = 'YYYY MMM DD'
                ws.cell(num_pp + 3, 16).alignment = Alignment(horizontal='center', vertical='center',
                                                              wrap_text=True)
        col_width = []
        for i in range(len(next(ws.iter_rows()))):
            col_letter = get_column_letter(i + 1)

            col_width.append(ws.column_dimensions[col_letter].width)

        for i, row in enumerate(ws):
            default_height = 12.5  # Corresponding to font size 12

            multiples_of_font_size = [default_height]
            for j, cell in enumerate(row):
                if cell.value is not None:
                    mul = 0
                    for v in str(cell.value).split('\n'):
                        mul += (math.ceil(len(v) / col_width[j]) * cell.font.size) * 1.1

                    if mul > 0:
                        multiples_of_font_size.append(mul)

            original_height = ws.row_dimensions[i + 1].height
            if original_height is None:
                original_height = default_height

            new_height = max(multiples_of_font_size)
            if original_height < new_height:
                ws.row_dimensions[i + 1].height = new_height

    date_file_to_base = str(datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S"))
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = 'Обеспеченность СИЗ ' + current_user.login_user + ' ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Обеспеченность СИЗ',
                                       access_status=user.access_user)

    db.session.add(link_file)
    db.session.commit()

    global progress_excel
    progress_excel = 100
    return False


def create_title(wb, index_shell, name_group):
    ws = wb.create_sheet(name_group, 0)
    wb.active = index_shell
    index_shell += 1
    fill_title = PatternFill(patternType='solid',
                             fill_type='solid',
                             fgColor=Color('00C0C0C0'))

    ws.merge_cells('A1:N2')
    ws.cell(1, 1).style = 'MyStyle'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = 'Норма выдачи'
    ws.cell(1, 1).fill = fill_title

    ws.merge_cells('O1:Q2')
    ws.merge_cells('R1:S2')
    ws.cell(1, 15).style = 'MyStyle'
    ws.cell(1, 15).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 15).fill = fill_title
    ws.cell(1, 18).style = 'MyStyle'
    ws.cell(1, 18).fill = fill_title
    ws.cell(1, 18).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 18).value = 'Потребность будущих периодов'
    ws.merge_cells('T1:T2')
    ws.merge_cells('U1:Y1')
    ws.cell(1, 20).style = 'MyStyle'
    ws.cell(1, 20).fill = fill_title
    ws.cell(1, 20).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 21).style = 'MyStyle'
    ws.cell(1, 21).fill = fill_title
    ws.cell(1, 21).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 21).value = 'Амортизационные затраты'
    ws.cell(2, 21).style = 'MyStyle'
    ws.cell(2, 21).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 21).value = 'Остаточный срок носки'
    ws.cell(2, 21).fill = fill_title
    ws.merge_cells('V2:W2')
    ws.cell(2, 22).style = 'MyStyle'
    ws.cell(2, 22).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 22).value = 'Срок носки заканчивается'
    ws.cell(2, 22).fill = fill_title
    ws.merge_cells('X2:Y2')
    ws.cell(2, 24).style = 'MyStyle'
    ws.cell(2, 24).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 24).value = 'Срок носки заканчивается'
    ws.cell(2, 24).fill = fill_title
    ws.merge_cells('Z1:Z3')
    ws.cell(1, 26).style = 'MyStyle'
    ws.cell(1, 26).fill = fill_title
    ws.cell(1, 26).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.column_dimensions[chr(1 + 64)].width = float(4.8 * 4.05)
    ws.cell(1, 26).value = 'ИТОГО необходимая сумма на 2020'

    title = {'№': 1.44,
             'Фамилия имя отчество': 6.77,
             'Профессия': 6.77,
             'Наименование структурного подразделения филиала': 4.76,
             'Участок': 2.32,
             'Размер одежды': 4.34,
             'Основание выдачи СИЗ': 3.88,
             '№ нормы СИЗ': 2.5,
             'Наименование специальной одежды, специальной обуви и других средств индивидуальной защиты': 12.2,
             'Товарный код по ОТТ': 5.43,
             'Стоимость СИЗ (за единицу)': 3.95,
             'Единица измерения': 3,
             'Кол-во': 3,
             'Период носки (месяцев)': 3,
             'Выдано (кол-во)': 3,
             'Дата выдачи': 3.24,
             'Текущая потребность': 3.24,
             'Дата следующей выдачи': 3,
             'Потребность к выдаче': 3,
             'СиЗ, подверженные амортизации': 3.8,
             '01.01.2020': 3.24,
             'в 2020': 3.24,
             'Сумма амортиз. начислений': 3.3,
             'в 2021 -………': 3.24,
             'Сумма амортиз. начислений.': 3.5}
    col = 1
    for key, value in title.items():
        ws.cell(3, col).style = 'MyStyle'
        ws.cell(3, col).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(3, col).value = key
        ws.cell(3, col).fill = fill_title
        ws.column_dimensions[chr(col + 64)].width = float(value * 4.05)
        col += 1

    col_width = []
    for i in range(len(next(ws.iter_rows()))):
        col_letter = get_column_letter(i + 1)

        # minimum_width = 20
        # current_width = ws.column_dimensions[col_letter].width
        # if not current_width or current_width < minimum_width:
        #     ws.column_dimensions[col_letter].width = minimum_width

        col_width.append(ws.column_dimensions[col_letter].width)

    for i, row in enumerate(ws):
        default_height = 12.5  # Corresponding to font size 12

        multiples_of_font_size = [default_height]
        for j, cell in enumerate(row):
            if cell.value is not None:
                mul = 0
                for v in str(cell.value).split('\n'):
                    mul += (math.ceil(len(v) / col_width[j]) * cell.font.size) * 1.1

                if mul > 0:
                    multiples_of_font_size.append(mul)

        original_height = ws.row_dimensions[i + 1].height
        if original_height is None:
            original_height = default_height

        new_height = max(multiples_of_font_size)
        if original_height < new_height:
            ws.row_dimensions[i + 1].height = new_height
    return ws


def export_info_working(user):
    wb = oxl.Workbook()
    ws = wb.active
    ws.title = 'Работники'
    xl_style = NamedStyle('MyTitle')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=14,
                         bold=True,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style.border = Border(left=Side(style='thin'),
                             right=Side(style='thin'),
                             top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style)
    xl_style = NamedStyle('MyStyle')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=12,
                         bold=False,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style.border = Border(left=Side(style='thin'),
                             right=Side(style='thin'),
                             top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style)

    fill_title = PatternFill(patternType='solid',
                             fill_type='solid',
                             fgColor=Color('00CADEBA'))

    title = {'№': 1.5,
             'Подразделение': 12,
             'Должность': 12,
             'Экзамен': 4,
             'Ф.И.О.': 12,
             'Таб.№': 3,
             'Группа': 2,
             'Разряд': 2,
             'Группа СИЗ': 12,
             'Является мол для подразделения': 12,
             'Пол': 2,
             'Устройство': 3,
             'Перевод': 3,
             'Зим.одежда': 5,
             'Лет.одежда': 5,
             'Зим.обувь': 5,
             'Лет.обувь': 5,
             'Шапка': 3,
             'Противогаз': 4,
             'Респиратор': 4,
             'Рукавицы': 4,
             'Перчатки': 4}
    col_num = {'№': 1,
               'Подразделение': 2,
               'Должность': 3,
               'Экзамен': 4,
               'Ф.И.О.': 5,
               'Таб.№': 6,
               'Группа': 7,
               'Разряд': 8,
               'Группа СИЗ': 9,
               'Является мол для подразделения': 10,
               'Пол': 11,
               'Устройство': 12,
               'Перевод': 13,
               'Зим.одежда': 14,
               'Лет.одежда': 15,
               'Зим.обувь': 16,
               'Лет.обувь': 17,
               'Шапка': 18,
               'Противогаз': 19,
               'Респиратор': 20,
               'Рукавицы': 21,
               'Перчатки': 22}
    col = 1
    for key, value in title.items():
        ws.cell(1, col).style = 'MyTitle'
        ws.cell(1, col).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(1, col).fill = fill_title
        ws.cell(1, col).value = key
        ws.column_dimensions[chr(col + 64)].width = float(value * 4.05)
        col += 1

    if user.status_user == 'root':
        working = work_mod.Working.query.all()
    else:
        working = work_mod.Working.query. \
            join(div_mod.Division, work_mod.Working.id_division == div_mod.Division.id). \
            filter(or_(div_mod.Division.access_status == user.access_user,
                       div_mod.Division.access_status == 'all')).all()
    row = 2
    for current_work in working:
        div = div_mod.Division.query.filter_by(id=current_work.id_division).first()
        all_pos_working = work_log.ActionWorking.get_position_working(current_work)

        for pos_working in all_pos_working:
            for key, value in col_num.items():
                ws.cell(row, value).style = 'MyStyle'
                ws.cell(row, value).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                col += 1

            ws.cell(row, col_num['№']).value = row - 1
            if div is None:
                ws.cell(row, col_num['Подразделение']).value = 'Не назначено'
                ws.cell(row, col_num['Должность']).value = 'Не назначено'
                ws.cell(row, col_num['Экзамен']).value = 'Не назначено'
            else:
                ws.cell(row, col_num['Подразделение']).value = div.division
                ws.cell(row, col_num['Должность']).value = pos_working.position
                exam_date = work_mod.WorkingPosition.query. \
                    filter(and_(work_mod.WorkingPosition.id_working == current_work.id,
                                work_mod.WorkingPosition.id_all_position == pos_working.id)).first()
                if exam_date.exam_date:
                    exam_show = exam_date.exam_date.strftime("%d.%m.%Y")
                else:
                    exam_show = 'Не назначено'
                ws.cell(row, col_num['Экзамен']).value = exam_show

            ws.cell(row, col_num['Ф.И.О.']).value = current_work.fio

            ws.cell(row, col_num['Таб.№']).value = current_work.personnel_number

            gr = work_mod.STDElectric.query.filter_by(id=current_work.id_electric).first()
            if gr:
                ws.cell(row, col_num['Группа']).value = gr.electric

            raz = work_mod.STDRating.query.filter_by(id=current_work.id_rating).first()
            if raz:
                ws.cell(row, col_num['Разряд']).value = raz.rating

            if work_log.ActionWorking.get_group_siz_working(current_work):
                list_group = work_log.ActionWorking.get_group_siz_working(current_work)
                text_group = ''
                # print(current_work.fio)
                for item_group in list_group:
                    if text_group != '':
                        text_group += ', '
                    if item_group.name_group_siz is not None:
                        text_group += item_group.name_group_siz
                ws.cell(row, col_num['Группа СИЗ']).value = text_group

            if div_mod.Division.query.filter_by(id=current_work.id_financially_responsible_division).first():
                mol = div_mod.Division.query.filter_by(id=current_work.id_financially_responsible_division).first()
                ws.cell(row, col_num['Является мол для подразделения']).value = mol.division

            gen = work_mod.STDGender.query.filter_by(id=current_work.id_gender_working).first()
            if gen:
                ws.cell(row, col_num['Пол']).value = gen.gender

            if current_work.date_begin:
                ws.cell(row, col_num['Устройство']).value = current_work.date_begin.strftime("%d.%m.%Y")

            if current_work.date_change:
                ws.cell(row, col_num['Перевод']).value = current_work.date_change.strftime("%d.%m.%Y")

            win_clot = work_mod.STDClothes.query.filter_by(id=current_work.id_winter_clothes).first()
            if win_clot:
                ws.cell(row, col_num['Зим.одежда']).value = win_clot.size_clothes

            summ_clot = work_mod.STDClothes.query.filter_by(id=current_work.id_summer_clothes).first()
            if summ_clot:
                ws.cell(row, col_num['Лет.одежда']).value = summ_clot.size_clothes

            win_foot = work_mod.STDFootwear.query.filter_by(id=current_work.id_winter_footwear).first()
            if win_foot:
                ws.cell(row, col_num['Зим.обувь']).value = win_foot.size_footwear

            summ_foot = work_mod.STDFootwear.query.filter_by(id=current_work.id_summer_footwear).first()
            if summ_foot:
                ws.cell(row, col_num['Лет.обувь']).value = summ_foot.size_footwear

            head = work_mod.STDHead.query.filter_by(id=current_work.id_head_size).first()
            if head:
                ws.cell(row, col_num['Шапка']).value = head.size_head

            gas_mask = work_mod.STDGasMask.query.filter_by(id=current_work.id_gas_mask_size).first()
            if gas_mask:
                ws.cell(row, col_num['Противогаз']).value = gas_mask.size_gas_mask

            mask = work_mod.STDMask.query.filter_by(id=current_work.id_mask_size).first()
            if mask:
                ws.cell(row, col_num['Респиратор']).value = mask.size_mask

            mitt = work_mod.STDMittens.query.filter_by(id=current_work.id_mittens).first()
            if mitt:
                ws.cell(row, col_num['Рукавицы']).value = mitt.size_mittens

            glov = work_mod.STDGloves.query.filter_by(id=current_work.id_gloves).first()
            if glov:
                ws.cell(row, col_num['Перчатки']).value = glov.size_gloves

            row += 1
    col_width = []
    for i in range(len(next(ws.iter_rows()))):
        col_letter = get_column_letter(i + 1)

        col_width.append(ws.column_dimensions[col_letter].width)

    for i, row in enumerate(ws):
        default_height = 12.5  # Corresponding to font size 12

        multiples_of_font_size = [default_height]
        for j, cell in enumerate(row):
            if cell.value is not None:
                mul = 0
                for v in str(cell.value).split('\n'):
                    mul += (math.ceil(len(v) / col_width[j]) * cell.font.size) * 1.1

                if mul > 0:
                    multiples_of_font_size.append(mul)

        original_height = ws.row_dimensions[i + 1].height
        if original_height is None:
            original_height = default_height

        new_height = max(multiples_of_font_size)
        if original_height < new_height:
            ws.row_dimensions[i + 1].height = new_height

    date_file_to_base = str(datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S"))
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = 'Работники ' + current_user.login_user + ' ' + date_file + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Информация по работникам',
                                       access_status=user.access_user)

    db.session.add(link_file)
    db.session.commit()


def export_order_siz(user, end_date):
    if user.status_user == 'root':
        working = work_mod.Working.query.all()
        all_progress = work_mod.Working.query.count()
    else:
        working = work_mod.Working.query.join(div_mod.Division,
                                              work_mod.Working.id_division == div_mod.Division.id). \
            filter(or_(div_mod.Division.access_status == user.access_user,
                       div_mod.Division.access_status == 'all')).all()
        all_progress = work_mod.Working.query.join(div_mod.Division,
                                                   work_mod.Working.id_division == div_mod.Division.id). \
            filter(or_(div_mod.Division.access_status == user.access_user,
                       div_mod.Division.access_status == 'all')).count()

    list_mol = []
    for mol in working:
        if mol.id_financially_responsible_division:
            list_mol.append(mol.id)
    list_order = []
    counts = 0
    for current_work in working:
        div = div_mod.Division.query.filter(div_mod.Division.id == current_work.id_division).first()
        warehouse_number = div.warehouse_number
    # // поправить для использования list_mol
        mol_fio = 'Не назначен'
        for mol in working:
            if mol.id_financially_responsible_division == div.id:
                fio = mol.fio.split()
                mol_fio = f'{fio[0]} {fio[1][0]}.{fio[2][0]}.'

        list_position_working = work_log.ActionWorking.get_position_working(current_work)
        for item_position in list_position_working:
            if item_position.id_group_siz:
                item_gender = work_mod.STDGender.query.filter_by(id=current_work.id_gender_working).first()
                item_group_siz = siz_mod.GroupSiz.query.filter_by(id=item_position.id_group_siz).first()
                if siz_mod.GroupSiz.query. \
                        filter(and_(siz_mod.GroupSiz.id_gender == item_gender.id,
                                    siz_mod.GroupSiz.name_group_siz == item_group_siz.name_group_siz)).first():
                    item_group_siz = siz_mod.GroupSiz.query. \
                        filter(and_(siz_mod.GroupSiz.id_gender == item_gender.id,
                                    siz_mod.GroupSiz.name_group_siz == item_group_siz.name_group_siz)).first()

                select_siz_in_group = siz_mod.SizInGroup.query. \
                    filter(siz_mod.SizInGroup.id_group_siz == item_group_siz.id).all()

                for this_siz_in_group in select_siz_in_group:
                    item_siz = siz_mod.AllSiz.query.filter_by(id=this_siz_in_group.id_siz).first()
                    type_siz = siz_mod.STDTypeSize.query.filter_by(id=item_siz.id_type_size).first()
                    show_size_working = work_log.ActionWorking.get_size_working_siz(current_work, type_siz)
                    if show_size_working is None:
                        show_size_working = '-'

                    # select_siz_in_ikar = in_ikar_mod.InIkar. \
                    #     query.filter(and_(in_ikar_mod.InIkar.personnel_number == current_work.personnel_number,
                    #                       in_ikar_mod.InIkar.id_all_siz == this_siz_in_group.id_siz)).all()

                    select_siz_in_ikar = select_siz_ikar(this_siz_in_group=this_siz_in_group.id_siz,
                                                         current_work=current_work.personnel_number)
                    # select_siz_in_ikar = in_ikar_mod.InIkar.query. \
                    #     join(siz_mod.GroupSizToReplace,
                    #          siz_mod.GroupSizToReplace.id_siz == this_siz_in_group.id_siz,
                    #          isouter=True). \
                    #     join(siz_mod.ReplacementSiz,
                    #          siz_mod.ReplacementSiz.id_group_siz_replace == siz_mod.GroupSizToReplace.id,
                    #          isouter=True). \
                    #     filter(and_(in_ikar_mod.InIkar.personnel_number == current_work.personnel_number,
                    #                 or_(in_ikar_mod.InIkar.id_all_siz == this_siz_in_group.id_siz,
                    #                     in_ikar_mod.InIkar.id_all_siz == siz_mod.ReplacementSiz.id_siz))). \
                    #     order_by(in_ikar_mod.InIkar.date_is_used_ikar.asc()). \
                    #     all()

                    quantity_need = this_siz_in_group.quantity
                    if select_siz_in_ikar:
                        for this_siz_ikar in select_siz_in_ikar:
                            next_date = add_months(this_siz_ikar.date_is_used_ikar, this_siz_in_group.term)
                            date = datetime.datetime.strptime(end_date, '%Y-%m-%d').date()
                            if next_date > date:
                                quantity_need -= this_siz_ikar.quantity_ikar

                    # if quantity_need > 0:
                    #     quantity_need_repl = quantity_need
                    #     if siz_mod.GroupSizToReplace.query.filter_by(id_siz=this_siz_in_group.id_siz).first():
                    #         select_group_siz_replacement = siz_mod.GroupSizToReplace.query. \
                    #             filter_by(id_siz=this_siz_in_group.id_siz).first()
                    #         if siz_mod.ReplacementSiz.query. \
                    #                 filter_by(id_group_siz_replace=select_group_siz_replacement.id).first():
                    #             replacement_siz = siz_mod.ReplacementSiz.query. \
                    #                 filter_by(id_group_siz_replace=select_group_siz_replacement.id).all()
                    #             for item_repl in replacement_siz:
                    #                 siz_in_ikar = in_ikar_mod.InIkar.query. \
                    #                     filter(and_(in_ikar_mod.InIkar.personnel_number ==
                    #                                 current_work.personnel_number,
                    #                                 in_ikar_mod.InIkar.id_all_siz == item_repl.id_siz)).all()
                    #                 if siz_in_ikar:
                    #                     for this_siz_ikar in siz_in_ikar:
                    #                         next_date = add_months(this_siz_ikar.date_is_used_ikar,
                    #                                                this_siz_in_group.term)
                    #                         date = datetime.datetime.strptime(end_date, '%Y-%m-%d').date()
                    #                         if next_date > date:
                    #                             quantity_need -= this_siz_ikar.quantity_ikar
                    #                     if quantity_need > 0:
                    #                         quantity_need_repl = quantity_need
                    #                 else:
                    #                     quantity_need_repl = quantity_need
                    #     quantity_need = quantity_need_repl

                    # проверка сиз в складе мол и в случае наличия в складе удаление из него


                    if quantity_need > 0:
                        list_order.append([])

                        list_order[counts].append(mol_fio)
                        list_order[counts].append(item_siz.siz_name + ' (' + item_siz.ott + ')')
                        list_order[counts].append(show_size_working)
                        fio = current_work.fio.split()
                        w_fio = f'{fio[0]} {fio[1][0]}.{fio[2][0]}.'
                        list_order[counts].append(w_fio)
                        list_order[counts].append(quantity_need)
                        counts += 1

    # print(list_order)
    wb = oxl.Workbook()
    ws = wb.active
    ws.title = 'Заявка СИЗ'
    xl_style = NamedStyle('MyTitle')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=14,
                         bold=True,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style.border = Border(left=Side(style='thin'),
                             right=Side(style='thin'),
                             top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style)
    xl_style = NamedStyle('MyStyle')
    fill_title = PatternFill(patternType='solid',
                             fill_type='solid',
                             fgColor=Color('00CADEBA'))
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=12,
                         bold=False,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style.border = Border(left=Side(style='thin'),
                             right=Side(style='thin'),
                             top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style)

    ws.cell(1, 1).value = 'мол'
    ws.cell(1, 1).style = 'MyTitle'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).fill = fill_title
    ws.column_dimensions[chr(1 + 64)].width = 15
    ws.cell(1, 2).value = 'Наименование СИЗ'
    ws.cell(1, 2).style = 'MyTitle'
    ws.cell(1, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 2).fill = fill_title
    ws.column_dimensions[chr(2 + 64)].width = 45
    ws.cell(1, 3).value = 'Размер'
    ws.cell(1, 3).style = 'MyTitle'
    ws.cell(1, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 3).fill = fill_title
    ws.column_dimensions[chr(3 + 64)].width = 18
    ws.cell(1, 4).value = 'Кол-во'
    ws.cell(1, 4).style = 'MyTitle'
    ws.cell(1, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 4).fill = fill_title
    ws.column_dimensions[chr(4 + 64)].width = 8
    ws.cell(1, 5).value = 'Кому'
    ws.cell(1, 5).style = 'MyTitle'
    ws.cell(1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 5).fill = fill_title
    ws.column_dimensions[chr(5 + 64)].width = 18
    ws.cell(1, 6).value = 'Кол-во'
    ws.cell(1, 6).style = 'MyTitle'
    ws.cell(1, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 6).fill = fill_title
    ws.column_dimensions[chr(6 + 64)].width = 8

    list_order.sort(key=lambda work_fio: work_fio[3])
    list_order.sort(key=lambda mol_name: mol_name[0])
    list_order.sort(key=lambda size_std: size_std[2])
    list_order.sort(key=lambda name_siz: name_siz[1])

    row_size = 3
    row_info = 2
    row_add = 3
    prev_mol = list_order[0][0]
    prev_siz = list_order[0][1]
    prev_size = list_order[0][2]
    quantity = 0
    quantity_name_siz = 0

    for rows in range(0, len(list_order)):
        row = rows + row_add

        if prev_siz != list_order[rows][1]:
            ws.merge_cells('A' + str(row_info) + ':F' + str(row_info))
            ws.cell(row_info, 1).value = prev_siz + ' — ' + str(quantity_name_siz)
            ws.cell(row_info, 1).style = 'MyStyle'
            ws.cell(row_info, 1).fill = fill_title
            ws.cell(row_info, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            quantity_name_siz = 0
            if row_size < row - 1:
                ws.merge_cells('C' + str(row_size) + ':C' + str(row - 1))
                ws.merge_cells('D' + str(row_size) + ':D' + str(row - 1))
            ws.cell(row_size, 3).value = prev_size
            ws.cell(row_size, 3).style = 'MyStyle'
            ws.cell(row_size, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(row_size, 4).value = quantity
            ws.cell(row_size, 4).style = 'MyStyle'
            ws.cell(row_size, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            quantity = 0
            prev_size = list_order[rows][2]
            prev_siz = list_order[rows][1]
            row_info = row
            row_add += 1
            row = rows + row_add
            row_size = row

        ws.cell(row, 5).value = list_order[rows][3]
        ws.cell(row, 5).style = 'MyStyle'
        ws.cell(row, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(row, 6).value = list_order[rows][4]
        ws.cell(row, 6).style = 'MyStyle'
        ws.cell(row, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(row, 1).value = list_order[rows][0]
        ws.cell(row, 1).style = 'MyStyle'
        ws.cell(row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(row, 2).value = list_order[rows][1]
        ws.cell(row, 2).style = 'MyStyle'
        ws.cell(row, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        if prev_size != list_order[rows][2] or prev_mol != list_order[rows][0]:
            if row_size < row - 1:
                ws.merge_cells('C' + str(row_size) + ':C' + str(row - 1))
                ws.merge_cells('D' + str(row_size) + ':D' + str(row - 1))
            ws.cell(row_size, 3).value = prev_size
            ws.cell(row_size, 3).style = 'MyStyle'
            ws.cell(row_size, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(row_size, 4).value = quantity
            ws.cell(row_size, 4).style = 'MyStyle'
            ws.cell(row_size, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            quantity = 0
            row_size = row
            prev_size = list_order[rows][2]
            prev_mol = list_order[rows][0]

        if rows == len(list_order) - 1:
            ws.merge_cells('A' + str(row_info) + ':F' + str(row_info))
            ws.cell(row_info, 1).value = prev_siz + ' — ' + str(quantity_name_siz)
            ws.cell(row_info, 1).style = 'MyStyle'
            ws.cell(row_info, 1).fill = fill_title
            ws.cell(row_info, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            if row_size < row - 1:
                ws.merge_cells('C' + str(row_size) + ':C' + str(row - 1))
                ws.merge_cells('D' + str(row_size) + ':D' + str(row - 1))
            ws.cell(row_size, 3).value = prev_size
            ws.cell(row_size, 3).style = 'MyStyle'
            ws.cell(row_size, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(row_size, 4).value = quantity
            ws.cell(row_size, 4).style = 'MyStyle'
            ws.cell(row_size, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        quantity_name_siz += int(list_order[rows][4])
        quantity += int(list_order[rows][4])

    col_width = []
    for i in range(len(next(ws.iter_rows()))):
        col_letter = get_column_letter(i + 1)

        col_width.append(ws.column_dimensions[col_letter].width)

    for i, row in enumerate(ws):
        default_height = 12.5  # Corresponding to font size 12

        multiples_of_font_size = [default_height]
        for j, cell in enumerate(row):
            if cell.value is not None:
                mul = 0
                for v in str(cell.value).split('\n'):
                    mul += (math.ceil(len(v) / col_width[j]) * cell.font.size) * 1.1

                if mul > 0:
                    multiples_of_font_size.append(mul)

        original_height = ws.row_dimensions[i + 1].height
        if original_height is None:
            original_height = default_height

        new_height = max(multiples_of_font_size)
        if original_height < new_height:
            ws.row_dimensions[i + 1].height = new_height

    global progress_excel
    progress_excel = 100

    date_file_to_base = str(datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S"))
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = 'Заявка СИЗ ' + current_user.login_user + ' сформирована ' + \
                      str(date_file) + ' по дату ' + end_date + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Заявка средств индивидуальной защиты',
                                       access_status=user.access_user)

    db.session.add(link_file)
    db.session.commit()
    return False


def export_key_neural(user):
    wb = oxl.Workbook()
    ws = wb.active
    ws.title = 'Работники'
    xl_style = NamedStyle('MyStyle')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=12,
                         bold=True,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style.border = Border(left=Side(style='thin'),
                             right=Side(style='thin'),
                             top=Side(style='thin'),
                             bottom=Side(style='thin'))
    wb.add_named_style(xl_style)

    select_key = neural_mod.NeuralInputKeyWord.query.all()
    row = 1
    for current_key in select_key:
        ws.cell(row, 1).value = current_key.neural_key_word
        ws.cell(row, 1).style = 'MyStyle'
        ws.cell(row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        row += 1

    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    name_file_excel = 'Ключевые слова нейросети ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file,
                                       description='Ключевые слова нейросети',
                                       access_status=user.access_user)

    db.session.add(link_file)
    db.session.commit()


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)


def select_siz_ikar(this_siz_in_group, current_work):
    return in_ikar_mod.InIkar.query. \
        join(siz_mod.GroupSizToReplace,
             siz_mod.GroupSizToReplace.id_siz == this_siz_in_group,
             isouter=True). \
        join(siz_mod.ReplacementSiz,
             siz_mod.ReplacementSiz.id_group_siz_replace == siz_mod.GroupSizToReplace.id,
             isouter=True). \
        filter(and_(in_ikar_mod.InIkar.personnel_number == current_work,
                    or_(in_ikar_mod.InIkar.id_all_siz == this_siz_in_group,
                        in_ikar_mod.InIkar.id_all_siz == siz_mod.ReplacementSiz.id_siz))). \
        order_by(in_ikar_mod.InIkar.date_is_used_ikar.asc()). \
        all()
