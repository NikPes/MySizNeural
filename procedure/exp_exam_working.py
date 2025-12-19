import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from flask_login import current_user
import datetime
import calendar
from sqlalchemy import or_, and_
from datetime import timedelta
from app import db

from config import basedir
import models.division_models as div_mod
import models.downloads_models as down_mod
import logic_models.working_logic as work_log
import models.subject_models as subj_mod
import models.working_models as work_mod

progress_excel = 0


def progress(rows, index):
    global progress_excel
    progress_excel = round(100 / rows * index)


def export_exam_graphics():
    current_date = datetime.datetime.now()
    wb = oxl.Workbook()
    index_shell = 0

    xl_style_cap = NamedStyle('MyStyleCap')
    xl_style_cap.font = Font(name='Franklin Gothic Book',
                             size=12,
                             bold=False,
                             italic=False,
                             underline='none',
                             strike=False,
                             color='FF000000')
    wb.add_named_style(xl_style_cap)

    xl_style_body = NamedStyle('MyStyleBody')
    xl_style_body.font = Font(name='Franklin Gothic Book',
                              size=12,
                              bold=False,
                              italic=False,
                              underline='none',
                              strike=False,
                              color='FF000000')

    xl_style_body.border = Border(left=Side(style='thin'),
                                  right=Side(style='thin'),
                                  top=Side(style='thin'),
                                  bottom=Side(style='thin'))
    wb.add_named_style(xl_style_body)

    this_progress = 0
    col_num = {'№ п/п': 1,
               'Фамилия И.О.': 2,
               'Профессия, должность': 3,
               'Дата предыдущей проверки': 4,
               'По графику': 5,
               'Фактически': 6,
               'Примечание': 7}

    std_role = work_mod.STDRoleListCommissionExam.query.filter_by(role_list='Утверждает').first()
    select_working_assert = None
    select_working_dev = None
    if work_mod.MemberCommissionExamGraphics.query. \
            filter(and_(work_mod.MemberCommissionExamGraphics.access_status == current_user.access_user,
                        work_mod.MemberCommissionExamGraphics.id_std_role == std_role.id)). \
            first():
        select_working_assert = work_mod.Working.query. \
            join(work_mod.MemberCommissionExamGraphics). \
            filter(and_(work_mod.MemberCommissionExamGraphics.access_status == current_user.access_user,
                        work_mod.MemberCommissionExamGraphics.id_std_role == std_role.id)). \
            filter(work_mod.Working.id == work_mod.MemberCommissionExamGraphics.id_working). \
            first()

        std_role = work_mod.STDRoleListCommissionExam.query.filter_by(role_list='Разработчик').first()
    if work_mod.MemberCommissionExamGraphics.query. \
            filter(and_(work_mod.MemberCommissionExamGraphics.access_status == current_user.access_user,
                        work_mod.MemberCommissionExamGraphics.id_std_role == std_role.id)). \
            first():
        select_working_dev = work_mod.Working.query. \
            join(work_mod.MemberCommissionExamGraphics). \
            filter(and_(work_mod.MemberCommissionExamGraphics.access_status == current_user.access_user,
                        work_mod.MemberCommissionExamGraphics.id_std_role == std_role.id)). \
            filter(work_mod.Working.id == work_mod.MemberCommissionExamGraphics.id_working). \
            first()

    select_subject = subj_mod.Subject.query.filter_by(access_status=current_user.access_user).all()
    for item_subject in select_subject:
        name_subject = item_subject.name_subject

        select_pos_type = div_mod.STDPosType.query.all()
        for item_pos_type in select_pos_type:
            name_position_type = 'по основной профессии'
            count_position = work_mod.WorkingPosition.query. \
                filter(subj_mod.SubjectDiv.id_subject == item_subject.id). \
                filter(work_mod.Working.id_division == subj_mod.SubjectDiv.id_division). \
                join(div_mod.STDMeaningPos, div_mod.STDMeaningPos.meaning == 'Рабочий'). \
                join(div_mod.STDPosType, div_mod.STDPosType.pos_type == 'Основная'). \
                filter(and_(div_mod.AllPosition.id_position_type == item_pos_type.id,
                            div_mod.AllPosition.id_meaning_pos == div_mod.STDMeaningPos.id,
                            div_mod.AllPosition.id_position_type == div_mod.STDPosType.id)). \
                filter(or_(work_mod.STDTypeExamCommission.type_commission == 'объект',
                           work_mod.STDTypeExamCommission.type_commission == 'объект+филиал')). \
                filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                            work_mod.WorkingPosition.exam_date is not None,
                            work_mod.WorkingPosition.id_type_commission == work_mod.STDTypeExamCommission.id)). \
                filter(work_mod.WorkingPosition.id_working == work_mod.Working.id).count()
            if count_position > 0:
                select_list_position = work_mod.WorkingPosition.query. \
                    filter(subj_mod.SubjectDiv.id_subject == item_subject.id). \
                    filter(work_mod.Working.id_division == subj_mod.SubjectDiv.id_division). \
                    join(div_mod.STDMeaningPos, div_mod.STDMeaningPos.meaning == 'Рабочий'). \
                    join(div_mod.STDPosType, div_mod.STDPosType.pos_type == 'Основная'). \
                    filter(and_(div_mod.AllPosition.id_position_type == item_pos_type.id,
                                div_mod.AllPosition.id_meaning_pos == div_mod.STDMeaningPos.id,
                                div_mod.AllPosition.id_position_type == div_mod.STDPosType.id)). \
                    filter(or_(work_mod.STDTypeExamCommission.type_commission == 'объект',
                               work_mod.STDTypeExamCommission.type_commission == 'объект+филиал')). \
                    filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                                work_mod.WorkingPosition.exam_date is not None,
                                work_mod.WorkingPosition.id_type_commission == work_mod.STDTypeExamCommission.id)). \
                    filter(work_mod.Working.id == work_mod.WorkingPosition.id_working). \
                    order_by(work_mod.WorkingPosition.exam_date.asc()). \
                    all()
                ws = create_title(wb, index_shell, name_position_type, name_subject, select_working_assert,
                                  select_working_dev, current_date, select_list_position)

            name_position_type = 'по совмещаемым профессиям'
            count_position = work_mod.WorkingPosition.query. \
                filter(subj_mod.SubjectDiv.id_subject == item_subject.id). \
                filter(work_mod.Working.id_division == subj_mod.SubjectDiv.id_division). \
                join(div_mod.STDMeaningPos, div_mod.STDMeaningPos.meaning == 'Рабочий'). \
                join(div_mod.STDPosType, div_mod.STDPosType.pos_type == 'Совмещение'). \
                filter(and_(div_mod.AllPosition.id_position_type == item_pos_type.id,
                            div_mod.AllPosition.id_meaning_pos == div_mod.STDMeaningPos.id,
                            div_mod.AllPosition.id_position_type == div_mod.STDPosType.id,
                            div_mod.AllPosition.position != 'Ответственный за контроль ГВС')). \
                filter(or_(work_mod.STDTypeExamCommission.type_commission == 'объект',
                           work_mod.STDTypeExamCommission.type_commission == 'объект+филиал')). \
                filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                            work_mod.WorkingPosition.exam_date is not None,
                            work_mod.WorkingPosition.id_type_commission == work_mod.STDTypeExamCommission.id)). \
                filter(work_mod.WorkingPosition.id_working == work_mod.Working.id).count()
            if count_position > 0:
                select_list_position = work_mod.WorkingPosition.query. \
                    filter(subj_mod.SubjectDiv.id_subject == item_subject.id). \
                    filter(work_mod.Working.id_division == subj_mod.SubjectDiv.id_division). \
                    join(div_mod.STDMeaningPos, div_mod.STDMeaningPos.meaning == 'Рабочий'). \
                    join(div_mod.STDPosType, div_mod.STDPosType.pos_type == 'Совмещение'). \
                    filter(and_(div_mod.AllPosition.id_position_type == item_pos_type.id,
                                div_mod.AllPosition.id_meaning_pos == div_mod.STDMeaningPos.id,
                                div_mod.AllPosition.id_position_type == div_mod.STDPosType.id,
                                div_mod.AllPosition.position != 'Ответственный за контроль ГВС')). \
                    filter(or_(work_mod.STDTypeExamCommission.type_commission == 'объект',
                               work_mod.STDTypeExamCommission.type_commission == 'объект+филиал')). \
                    filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                                work_mod.WorkingPosition.exam_date is not None,
                                work_mod.WorkingPosition.id_type_commission == work_mod.STDTypeExamCommission.id)). \
                    filter(work_mod.Working.id == work_mod.WorkingPosition.id_working). \
                    order_by(work_mod.WorkingPosition.exam_date.asc()). \
                    all()
                ws = create_title(wb, index_shell, name_position_type, name_subject, select_working_assert,
                                  select_working_dev, current_date, select_list_position)

            name_position_type = 'для лиц проводящих контроль и анализ воздушной среды'
            count_position = work_mod.WorkingPosition.query. \
                filter(subj_mod.SubjectDiv.id_subject == item_subject.id). \
                filter(work_mod.Working.id_division == subj_mod.SubjectDiv.id_division). \
                join(div_mod.STDMeaningPos, div_mod.STDMeaningPos.meaning == 'Рабочий'). \
                join(div_mod.STDPosType, div_mod.STDPosType.pos_type == 'Совмещение'). \
                filter(and_(div_mod.AllPosition.id_position_type == item_pos_type.id,
                            div_mod.AllPosition.id_meaning_pos == div_mod.STDMeaningPos.id,
                            div_mod.AllPosition.id_position_type == div_mod.STDPosType.id,
                            div_mod.AllPosition.position == 'Ответственный за контроль ГВС')). \
                filter(or_(work_mod.STDTypeExamCommission.type_commission == 'объект',
                           work_mod.STDTypeExamCommission.type_commission == 'объект+филиал')). \
                filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                            work_mod.WorkingPosition.exam_date is not None,
                            work_mod.WorkingPosition.id_type_commission == work_mod.STDTypeExamCommission.id)). \
                filter(work_mod.WorkingPosition.id_working == work_mod.Working.id).count()
            if count_position > 0:
                select_list_position = work_mod.WorkingPosition.query. \
                    filter(subj_mod.SubjectDiv.id_subject == item_subject.id). \
                    filter(work_mod.Working.id_division == subj_mod.SubjectDiv.id_division). \
                    join(div_mod.STDMeaningPos, div_mod.STDMeaningPos.meaning == 'Рабочий'). \
                    join(div_mod.STDPosType, div_mod.STDPosType.pos_type == 'Совмещение'). \
                    filter(and_(div_mod.AllPosition.id_position_type == item_pos_type.id,
                                div_mod.AllPosition.id_meaning_pos == div_mod.STDMeaningPos.id,
                                div_mod.AllPosition.id_position_type == div_mod.STDPosType.id,
                                div_mod.AllPosition.position == 'Ответственный за контроль ГВС')). \
                    filter(or_(work_mod.STDTypeExamCommission.type_commission == 'объект',
                               work_mod.STDTypeExamCommission.type_commission == 'объект+филиал')). \
                    filter(and_(work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id,
                                work_mod.WorkingPosition.exam_date is not None,
                                work_mod.WorkingPosition.id_type_commission == work_mod.STDTypeExamCommission.id)). \
                    filter(work_mod.Working.id == work_mod.WorkingPosition.id_working). \
                    order_by(work_mod.WorkingPosition.exam_date.asc()). \
                    all()
                create_title(wb, index_shell, name_position_type, name_subject, select_working_assert,
                             select_working_dev, current_date, select_list_position)

        global progress_excel
        progress_excel = 100
        date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
        date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
        name_file = 'Годовой график экзаменов на ' + str(current_date.year + 1) + ' ' + current_user.login_user + \
                    ' ' + date_file + '.xlsx'
        href = basedir + '/download/' + name_file
        wb.save(href)

        link_file = down_mod.LinkDownloads(name_file=name_file,
                                           href_file=href,
                                           date_create=date_file_to_base,
                                           description='Годовой график экзаменов на ' + str(current_date.year + 1),
                                           access_status=current_user.access_user)

        db.session.add(link_file)
        db.session.commit()
    return False


def create_title(wb, index_shell, name_position_type, name_subject, select_working_assert, select_working_dev,
                 current_date,
                 select_list_position):
    ws = wb.create_sheet(name_subject + ' ' + name_position_type[:6], index_shell)
    wb.active = index_shell
    index_shell += 1

    title = {'№ п/п': 1.5,
             'Фамилия И.О.': 12,
             'Профессия, должность': 12,
             'Дата предыдущей проверки': 8,
             'По графику': 8,
             'Фактически': 8,
             'Примечание': 8}

    ws.merge_cells('A1:G1')
    ws.cell(1, 1).style = 'MyStyleCap'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = 'ФИЛИАЛ АО "ТРАНСНЕФТЬ - ПРИВОЛГП"'

    ws.merge_cells('A2:G2')
    ws.cell(2, 1).style = 'MyStyleCap'
    ws.cell(2, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 1).value = 'БУГУРУСЛАНСКОЕ РАЙОННОЕ НЕФТЕПРОВОДНОЕ УПРАВЛЕНИЕ'

    ws.merge_cells('F4:G4')
    ws.cell(4, 6).style = 'MyStyleCap'
    ws.cell(4, 6).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(4, 6).value = 'УТВЕРЖДАЮ'

    ws.row_dimensions[4].height = 24

    if select_working_assert:
        pos_working = work_log.ActionWorking.get_position_working(select_working_assert, 'Основная')
        fio = select_working_assert.fio.split()
        fio_assert_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    else:
        pos_working = 'не назначен'
        fio_assert_show = 'не назначен'
    ws.merge_cells('F5:G5')
    ws.cell(5, 6).style = 'MyStyleCap'
    ws.cell(5, 6).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    try:
        ws.cell(5, 6).value = pos_working.position + ' ' + name_subject
    except:
        ws.cell(5, 6).value = pos_working + ' ' + name_subject
    ws.row_dimensions[5].height = 24

    ws.merge_cells('F6:G6')
    ws.cell(6, 6).style = 'MyStyleCap'
    ws.cell(6, 6).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(6, 6).value = '___________ ' + fio_assert_show

    ws.row_dimensions[6].height = 24

    ws.merge_cells('F7:G7')
    ws.cell(7, 6).style = 'MyStyleCap'
    ws.cell(7, 6).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(7, 6).value = get_date(current_date)

    ws.row_dimensions[7].height = 24

    ws.merge_cells('A9:G9')
    ws.cell(9, 1).style = 'MyStyleCap'
    ws.cell(9, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(9, 1).value = 'ГРАФИК'

    ws.merge_cells('A10:G10')
    ws.cell(10, 1).style = 'MyStyleCap'
    ws.cell(10, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(10, 1).value = 'проверки знаний по охране труда рабочего персонала ЛПДС "Кротовка" на ' + \
                           str(int(current_date.year) + 1) + ' год'

    ws.merge_cells('A11:G11')
    ws.cell(11, 1).style = 'MyStyleCap'
    ws.cell(11, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 1).value = name_position_type

    col = 1
    for key, value in title.items():
        ws.cell(12, col).style = 'MyStyleBody'
        ws.cell(12, col).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(12, col).value = key
        ws.column_dimensions[chr(col + 64)].width = float(value * 4.05)
        col += 1

    row = 13
    num = 1
    for item_position in select_list_position:
        ws.cell(row, 1).style = 'MyStyleBody'
        ws.cell(row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(row, 1).value = num

        select_working = work_mod.Working.query.get(item_position.id_working)
        ws.cell(row, 2).style = 'MyStyleBody'
        ws.cell(row, 2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(row, 2).value = select_working.fio

        select_position = div_mod.AllPosition.query.get(item_position.id_all_position)
        ws.cell(row, 3).style = 'MyStyleBody'
        ws.cell(row, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(row, 3).value = select_position.position

        ws.cell(row, 4).style = 'MyStyleBody'
        ws.cell(row, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(row, 4).value = item_position.exam_date.strftime("%d.%m.%Y")

        date_next_exam = get_date_next_exam(item_position.exam_date)
        date_next_exam = date_next_exam - timedelta(days=1)
        if date_next_exam.weekday() == 5 or date_next_exam.weekday() == 6:
            date_next_exam = date_next_exam - timedelta(days=2)

        ws.cell(row, 5).style = 'MyStyleBody'
        ws.cell(row, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(row, 5).value = date_next_exam.strftime("%d.%m.%Y")

        ws.cell(row, 6).style = 'MyStyleBody'
        ws.cell(row, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(row, 7).style = 'MyStyleBody'
        ws.cell(row, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.row_dimensions[row].height = 30

        row += 1
        num += 1

    row += 4
    if select_working_dev:
        pos_working = work_log.ActionWorking.get_position_working(select_working_dev, 'Основная')
        fio = select_working_dev.fio.split()
        fio_dev_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    else:
        pos_working = 'не назначен'
        fio_dev_show = 'не назначен'

    ws.merge_cells('A' + str(row) + ':G' + str(row))
    ws.cell(row, 1).style = 'MyStyleCap'
    ws.cell(row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    try:
        ws.cell(row, 1).value = pos_working.position + ' ' + name_subject + '                                           ' \
                                                                            '                                           ' \
                                                                            '             ' + fio_dev_show
    except:
        ws.cell(row,
                1).value = pos_working + ' ' + name_subject + '                                           ' \
                                                                       '                                           ' \
                                                                       '             ' + fio_dev_show
    ws = wb.create_sheet('Ознакомление ' + name_subject + ' ' + name_position_type[:6], index_shell)
    wb.active = index_shell
    index_shell += 1

    title = {'№ п/п': 1.5,
             'Фамилия И.О.': 12,
             'Профессия/должность': 12,
             'Дата': 8,
             'Подпись': 8}

    ws.merge_cells('A1:E1')
    ws.cell(1, 1).style = 'MyStyleCap'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = 'Лист ознакомления'

    ws.merge_cells('A2:E2')
    ws.cell(2, 1).style = 'MyStyleCap'
    ws.cell(2, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 1).value = 'с графиком проверки знаний по охране труда на ' + str(int(current_date.year) + 1) + ' год'

    ws.merge_cells('A3:E3')
    ws.cell(3, 1).style = 'MyStyleCap'
    ws.cell(3, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 1).value = name_position_type

    col = 1
    for key, value in title.items():
        ws.cell(5, col).style = 'MyStyleBody'
        ws.cell(5, col).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(5, col).value = key
        ws.column_dimensions[chr(col + 64)].width = float(value * 4.05)
        col += 1

    row = 6
    num = 1
    list_pos_temp = []
    for item_position in select_list_position:
        if item_position.id_working not in list_pos_temp:
            list_pos_temp.append(item_position.id_working)

            ws.cell(row, 1).style = 'MyStyleBody'
            ws.cell(row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(row, 1).value = num

            select_working = work_mod.Working.query.get(item_position.id_working)
            ws.cell(row, 2).style = 'MyStyleBody'
            ws.cell(row, 2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            ws.cell(row, 2).value = select_working.fio

            select_position = div_mod.AllPosition.query.get(item_position.id_all_position)
            ws.cell(row, 3).style = 'MyStyleBody'
            ws.cell(row, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            ws.cell(row, 3).value = select_position.position

            ws.cell(row, 4).style = 'MyStyleBody'
            ws.cell(row, 4).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

            ws.cell(row, 5).style = 'MyStyleBody'
            ws.cell(row, 5).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

            ws.row_dimensions[row].height = 30

            row += 1
            num += 1

    # col_width = []
    # for i in range(len(next(ws.iter_rows()))):
    #     col_letter = get_column_letter(i + 1)
    #
    #     # minimum_width = 20
    #     # current_width = ws.column_dimensions[col_letter].width
    #     # if not current_width or current_width < minimum_width:
    #     #     ws.column_dimensions[col_letter].width = minimum_width
    #
    #     col_width.append(ws.column_dimensions[col_letter].width)
    #
    # for i, row in enumerate(ws):
    #     default_height = 12.5  # Corresponding to font size 12
    #
    #     multiples_of_font_size = [default_height]
    #     for j, cell in enumerate(row):
    #         if cell.value is not None:
    #             mul = 0
    #             for v in str(cell.value).split('\n'):
    #                 mul += (math.ceil(len(v) / col_width[j]) * cell.font.size) * 1.1
    #
    #             if mul > 0:
    #                 multiples_of_font_size.append(mul)
    #
    #     original_height = ws.row_dimensions[i + 1].height
    #     if original_height is None:
    #         original_height = default_height
    #
    #     new_height = max(multiples_of_font_size)
    #     if original_height < new_height:
    #         ws.row_dimensions[i + 1].height = new_height
    return ws


def get_date(date):
    day_list = ['первое', 'второе', 'третье', 'четвёртое',
                'пятое', 'шестое', 'седьмое', 'восьмое',
                'девятое', 'десятое', 'одиннадцатое', 'двенадцатое',
                'тринадцатое', 'четырнадцатое', 'пятнадцатое', 'шестнадцатое',
                'семнадцатое', 'восемнадцатое', 'девятнадцатое', 'двадцатое',
                'двадцать первое', 'двадцать второе', 'двадцать третье',
                'двадацать четвёртое', 'двадцать пятое', 'двадцать шестое',
                'двадцать седьмое', 'двадцать восьмое', 'двадцать девятое',
                'тридцатое', 'тридцать первое']
    month_list = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
                  'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
    date_list = date.strftime("%d.%m.%Y").split('.')
    return ('"' + date_list[0] + '"' + ' ' +
            month_list[int(date_list[1]) - 1] + ' ' +
            date_list[2] + ' года')


def get_date_next_exam(source_date):
    month = source_date.month - 1 + 12
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)
