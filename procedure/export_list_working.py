import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side
from flask_login import current_user
import datetime
from sqlalchemy import or_
from app import db

from config import basedir
import models.downloads_models as down_mod
import models.division_models as div_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log

progress_excel = 0


def progress(rows, index):
    global progress_excel
    progress_excel = round(100 / rows * index)


def export_list_working():
    current_date = datetime.datetime.now()
    wb = oxl.Workbook()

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

    ws = wb.create_sheet(current_date.strftime("%d.%m.%Y"), 0)
    wb.active = 0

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
    ws.cell(2, 1).value = 'с '

    col = 1
    for key, value in title.items():
        ws.cell(5, col).style = 'MyStyleBody'
        ws.cell(5, col).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(5, col).value = key
        ws.column_dimensions[chr(col + 64)].width = float(value * 4.05)
        col += 1

    if current_user.status_user == 'root':
        select_working = work_mod.Working.query. \
            order_by(work_mod.Working.fio.asc()). \
            all()
    else:
        access = current_user.access_user
        select_working = work_mod.Working.query. \
            join(div_mod.Division).filter(or_(div_mod.Division.access_status == access,
                                              div_mod.Division.access_status == 'all')). \
            filter(work_mod.Working.id_division == div_mod.Division.id). \
            order_by(work_mod.Working.fio.asc()). \
            all()
    row = 6
    num = 1
    for item_working in select_working:
        ws.cell(row, 1).style = 'MyStyleBody'
        ws.cell(row, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(row, 1).value = num

        ws.cell(row, 2).style = 'MyStyleBody'
        ws.cell(row, 2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        ws.cell(row, 2).value = item_working.fio

        select_position = work_log.ActionWorking.get_position_working(item_working, 'Основная')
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

    global progress_excel
    progress_excel = 100
    date_file_to_base = str(current_date.strftime("%d.%m.%Y %H:%M:%S"))
    date_file = date_file_to_base.replace(":", "_")
    name_file_excel = 'Список работников ' + current_user.login_user + \
                      ' ' + date_file + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Список работников ' + str(current_date.year),
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()

    return False
