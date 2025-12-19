import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side
from flask_login import current_user
import datetime
import calendar
from sqlalchemy import or_


from config import basedir
import models.division_models as div_mod
import models.working_models as work_mod
import models.training_courses_models as train_mod
import logic_models.working_logic as work_log


progress_excel = 0


def progress(rows, index):
    global progress_excel
    progress_excel = round(100 / rows * index)


def export_courses(access):
    global progress_excel
    current_now_date = datetime.datetime.now().date()
    date_request = add_months(current_now_date, 12)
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

    ws = wb.create_sheet('Заявка', 0)
    wb.active = index_shell

    select_working = work_mod.Working.query.\
        join(div_mod.Division).filter(or_(div_mod.Division.access_status == access,
                                          div_mod.Division.access_status == 'all')).\
        filter(work_mod.Working.id_division == div_mod.Division.id).\
        all()
    working_count = work_mod.Working.query.\
        join(div_mod.Division).filter(or_(div_mod.Division.access_status == access,
                                          div_mod.Division.access_status == 'all')).\
        filter(work_mod.Working.id_division == div_mod.Division.id).\
        count()
    in_progress = 0

    title = {'№ п/п': 1.5,
             'Фамилия И.О.': 12,
             'Профессия/должность': 12,
             'Вид обучения': 12,
             'Наименование ОУ': 8,
             'Наименование программы (курса) обучения': 12,
             'Норматив периодичности обучения по программе (курсу) указанной в графе 6': 12,
             'Обоснование необходимости обучения (наименование нормативного правового акта Российской Федерации или '
             'нормативного документа (пункт, подпункт)б в соответствии с которым проводится обучение, заявка от '
             'руководства)': 15}

    col_num = {'№ п/п': 1,
             'Фамилия И.О.': 2,
             'Профессия': 3,
             'Вид обучения': 4,
             'Наименование ОУ': 5,
             'Наименование программы': 6,
             'Норматив': 7,
             'Обоснование': 8}

    col = 1
    for key, value in title.items():
        ws.cell(5, col).style = 'MyStyle'
        ws.cell(5, col).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(5, col).value = key
        ws.cell(6, col).style = 'MyStyle'
        ws.cell(6, col).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(6, col).value = col
        ws.column_dimensions[chr(col + 64)].width = float(value * 4.05)
        col += 1

    row_cell = 7
    for item_working in select_working:
        progress(working_count, in_progress)
        select_working_course = train_mod.WorkingCourses.query.\
            filter(train_mod.WorkingCourses.id_working == item_working.id).\
            all()
        for item_courses in select_working_course:
            training_courses = train_mod.TrainingCourses.query.get(item_courses.id_training_courses)
            boo = False
            if item_courses.date_documents is None:
                boo = True
            else:
                date_current = add_months(item_courses.date_documents, training_courses.period_training_courses)
                if date_request.year <= date_current.year:
                    boo = True
            if boo:
                for key, value in col_num.items():
                    ws.cell(row_cell, value).style = 'MyStyle'
                    ws.cell(row_cell, value).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
                    col += 1
                if training_courses.period_training_courses == 3:
                    period = '1 раз в 3 года'
                elif training_courses.period_training_courses == 5:
                    period = '1 раз в 5 лет'
                else:
                    period = '-'
                profession = work_log.ActionWorking.get_position_working(item_working, 'Основная')
                ws.cell(row_cell, col_num['№ п/п']).value = in_progress + 1
                ws.cell(row_cell, col_num['Фамилия И.О.']).value = item_working.fio
                ws.cell(row_cell, col_num['Профессия']).value = profession.position
                ws.cell(row_cell, col_num['Вид обучения']).value = 'Очное'
                ws.cell(row_cell, col_num['Наименование ОУ']).value = 'НОУ ДПО НУК'
                ws.cell(row_cell, col_num['Наименование программы']).value = training_courses.name_training_courses
                ws.cell(row_cell, col_num['Норматив']).value = period
                ws.cell(row_cell, col_num['Обоснование']).value = training_courses.justification_courses

                row_cell += 1
        in_progress += 1

    date_file_to_base = str(datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"))
    date_file = date_file_to_base.replace(":", "-")
    name_file_excel = 'Заявка на курсы ' + current_user.login_user + ' ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    # link_file = down_mod.LinkDownloads(name_file=name_file_excel,
    #                                    href_file=href,
    #                                    date_create=date_file_to_base,
    #                                    description='Заявка на курсы ',
    #                                    access_status=access)
    #
    # db.session.add(link_file)
    # db.session.commit()

    global progress_excel
    progress_excel = 100
    return False

def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)
