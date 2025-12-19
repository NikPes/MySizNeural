import datetime
import zipfile
from docxtpl import DocxTemplate
import math

import openpyxl as oxl
from openpyxl.utils import get_column_letter
from flask_login import current_user
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side, PatternFill, Color
from sqlalchemy import and_, or_

import models.downloads_models as down_mod
import models.fixtures_models as fixt_mod
import models.isolate_models as iso_mod
import models.division_models as div_mod
import models.subject_models as subj_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log
from app import db
from config import basedir
import procedure.clear_name_file as cf

progress_bar = 0

# для документов Word
# 'subject_commission_chairman': Объект где работает председатель комиссии
# 'position_chairman': Должность председателя комиссии
# 'fio_chairman': И.О. Фамилия председателя комиссии
# 'num_act': № акта (id записи в базе)
# 'data_chairman': Дата утверждения документа
# 'inventory_number': Инвентарный номер
# 'order_commission': № и дата приказа комиссии
# 'test_date': Дата составления акта
# 'fixtures': Наименование приспособления
# 'carrying_capacity': Допустимая нагрузка
# 'calc_carrying_capacity': Допустимая нагрузка + 25%
# 'next_test_date': Следующая дата испытания
# 'member_commission_show_up': Состав комиссии в заголовке
# 'member_commission_show_down': Состав комиссии для подписания
# 'for_year': На год...


def export_journal_isolate(begin_date, end_date):
    export_label(begin_date=begin_date, end_date=end_date)
    export_journal(begin_date=begin_date, end_date=end_date)
    export_act(begin_date=begin_date, end_date=end_date)


def export_label(begin_date, end_date):
    wb = oxl.Workbook()
    ws = wb.active
    xl_style = NamedStyle('MyStyle')
    fill_title = PatternFill(patternType='solid',
                             fill_type='solid',
                             fgColor=Color('00CADEBA'))
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=11,
                         bold=True,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    xl_style.border = Border(left=Side(style='double'),
                             right=Side(style='thick'),
                             top=Side(style='double'),
                             bottom=Side(style='thick'))
    wb.add_named_style(xl_style)

    select_journal = iso_mod.JournalIsolate.query.order_by(iso_mod.JournalIsolate.division.asc()). \
        filter(and_(iso_mod.JournalIsolate.access_status == current_user.access_user,
                    begin_date <= iso_mod.JournalIsolate.test_date,
                    iso_mod.JournalIsolate.test_date <= end_date,
                    iso_mod.JournalIsolate.test_date != None)).all()

    rows = 1
    boo = False
    change_division_boo = True
    current_division = ''
    for i in range(0, len(select_journal), 2):
        if current_division != select_journal[i].division:
            change_division_boo = True
        if change_division_boo:
            current_division = select_journal[i].division
            change_division_boo = False
            ws = wb.create_sheet(select_journal[i].division[0:24], 0)
            rows = 1
            ws.column_dimensions[chr(1 + 64)].width = 1
            ws.column_dimensions[chr(2 + 64)].width = 51
            ws.column_dimensions[chr(3 + 64)].width = 1
            ws.column_dimensions[chr(4 + 64)].width = 51
            ws.row_dimensions[rows].height = 5
            rows += 1
        line1 = select_journal[i].division + '\n'
        line2 = select_journal[i].name_isolate + '\n'
        line3 = 'Инв.№ ' + select_journal[i].inventory_number + '\n'
        line4 = 'Дата последнего испытания: ' + select_journal[i].test_date.strftime("%d.%m.%Y") + '\n'
        line5 = 'Дата следующего испытания: ' + select_journal[i].next_test_date.strftime("%d.%m.%Y")
        ws.cell(rows, 2).value = line1 + line2 + line3 + line4 + line5
        ws.cell(rows, 2).style = 'MyStyle'
        ws.cell(rows, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 2).fill = fill_title
        ws.row_dimensions[rows].height = 80
        if (i + 1) < len(select_journal):

            if current_division != select_journal[i + 1].division:
                change_division_boo = True
            if change_division_boo:
                current_division = select_journal[i + 1].division
                change_division_boo = False
                ws = wb.create_sheet(select_journal[i + 1].division[0:24], 0)
                rows = 1
                ws.column_dimensions[chr(1 + 64)].width = 1
                ws.column_dimensions[chr(2 + 64)].width = 51
                ws.column_dimensions[chr(3 + 64)].width = 1
                ws.column_dimensions[chr(4 + 64)].width = 51
                ws.row_dimensions[rows].height = 5
                rows += 1
            line1 = select_journal[i + 1].division + '\n'
            line2 = select_journal[i + 1].name_isolate + '\n'
            line3 = 'Инв.№ ' + select_journal[i + 1].inventory_number + '\n'
            line4 = 'Дата последнего испытания: ' + select_journal[i].test_date.strftime("%d.%m.%Y") + '\n'
            line5 = 'Дата следующего испытания: ' + select_journal[i + 1].next_test_date.strftime("%d.%m.%Y")
            ws.cell(rows, 4).value = line1 + line2 + line3 + line4 + line5
            ws.cell(rows, 4).style = 'MyStyle'
            ws.cell(rows, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.cell(rows, 4).fill = fill_title
            ws.row_dimensions[rows].height = 80
        rows += 1
        ws.row_dimensions[rows].height = 5
        rows += 1
        boo = True
    if boo:
        date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
        date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
        name_file = 'Бирки ПШ с ' + begin_date + ' по ' + end_date + ' от ' + str(date_file) + '.xlsx'
        name_file = cf.clear_name_file(name_file)
        href = basedir + '/download/' + name_file
        wb.save(href)

        link_file = down_mod.LinkDownloads(name_file=name_file,
                                           href_file=href,
                                           date_create=date_file_to_base,
                                           description='Бирки ПШ',
                                           access_status=current_user.access_user)

        db.session.add(link_file)
        db.session.commit()


def export_journal(begin_date, end_date):
    wb = oxl.Workbook()
    ws = wb.active
    ws.title = 'Осмотр'
    xl_style = NamedStyle('title')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=10,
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

    # cooking title

    ws.row_dimensions[1].height = 35
    ws.row_dimensions[2].height = 35
    ws.row_dimensions[3].height = 20
    ws.merge_cells('A1:A3')
    ws.column_dimensions[chr(1 + 64)].width = 6
    ws.cell(1, 1).style = 'title'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = '№\nп/п'
    ws.cell(1, 1).fill = fill_title

    ws.merge_cells('B1:B3')
    ws.column_dimensions[chr(2 + 64)].width = 12
    ws.cell(1, 2).style = 'title'
    ws.cell(1, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 2).value = 'Инв.№'
    ws.cell(1, 2).fill = fill_title

    ws.merge_cells('C1:C3')
    ws.column_dimensions[chr(3 + 64)].width = 15
    ws.cell(1, 3).style = 'title'
    ws.cell(1, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 3).value = 'Дата испытания'
    ws.cell(1, 3).fill = fill_title

    ws.merge_cells('D1:D3')
    ws.column_dimensions[chr(4 + 64)].width = 18
    ws.cell(1, 4).style = 'title'
    ws.cell(1, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 4).value = 'Дата следующего испытания'
    ws.cell(1, 4).fill = fill_title

    ws.merge_cells('E1:E3')
    ws.column_dimensions[chr(5 + 64)].width = 10
    ws.cell(1, 5).style = 'title'
    ws.cell(1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 5).value = 'Результат внешнего осмотра'
    ws.cell(1, 5).fill = fill_title

    ws.merge_cells('F1:K1')
    ws.column_dimensions[chr(6 + 64)].width = 72
    ws.cell(1, 6).style = 'title'
    ws.cell(1, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 6).value = 'Результаты испытаний'
    ws.cell(1, 6).fill = fill_title

    ws.merge_cells('F2:G2')
    ws.column_dimensions[chr(7 + 64)].width = 24
    ws.cell(2, 6).style = 'title'
    ws.cell(2, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 6).value = 'Герметичности шланга'
    ws.cell(2, 6).fill = fill_title

    ws.merge_cells('H2:I2')
    ws.column_dimensions[chr(8 + 64)].width = 24
    ws.cell(2, 8).style = 'title'
    ws.cell(2, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 8).value = 'Прочности пояса'
    ws.cell(2, 8).fill = fill_title

    ws.merge_cells('J2:K2')
    ws.column_dimensions[chr(10 + 64)].width = 24
    ws.cell(2, 10).style = 'title'
    ws.cell(2, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 10).value = 'Прочности веревки при нагрузке'
    ws.cell(2, 10).fill = fill_title

    ws.column_dimensions[chr(6 + 64)].width = 12
    ws.cell(3, 6).style = 'title'
    ws.cell(3, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 6).value = 'Давление, кПа'
    ws.cell(3, 6).fill = fill_title

    ws.column_dimensions[chr(7 + 64)].width = 12
    ws.cell(3, 7).style = 'title'
    ws.cell(3, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 7).value = 'результат'
    ws.cell(3, 7).fill = fill_title

    ws.column_dimensions[chr(8 + 64)].width = 12
    ws.cell(3, 8).style = 'title'
    ws.cell(3, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 8).value = 'Нагрузка, кгс'
    ws.cell(3, 8).fill = fill_title

    ws.column_dimensions[chr(9 + 64)].width = 12
    ws.cell(3, 9).style = 'title'
    ws.cell(3, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 9).value = 'результат'
    ws.cell(3, 9).fill = fill_title

    ws.column_dimensions[chr(10 + 64)].width = 12
    ws.cell(3, 10).style = 'title'
    ws.cell(3, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 10).value = 'Нагрузка, кгс'
    ws.cell(3, 10).fill = fill_title

    ws.column_dimensions[chr(11 + 64)].width = 12
    ws.cell(3, 11).style = 'title'
    ws.cell(3, 11).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 11).value = 'результат'
    ws.cell(3, 11).fill = fill_title

    ws.merge_cells('L1:M2')
    ws.column_dimensions[chr(12 + 64)].width = 32
    ws.cell(1, 12).style = 'title'
    ws.cell(1, 12).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 12).value = 'Ответственный за исправное состояние противогазов'
    ws.cell(1, 12).fill = fill_title

    ws.column_dimensions[chr(12 + 64)].width = 16
    ws.cell(3, 12).style = 'title'
    ws.cell(3, 12).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 12).value = 'ФИО'
    ws.cell(3, 12).fill = fill_title

    ws.column_dimensions[chr(13 + 64)].width = 16
    ws.cell(3, 13).style = 'title'
    ws.cell(3, 13).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 13).value = 'подпись'
    ws.cell(3, 13).fill = fill_title

    ws.merge_cells('N1:P2')
    ws.column_dimensions[chr(14 + 64)].width = 48
    ws.cell(1, 14).style = 'title'
    ws.cell(1, 14).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 14).value = 'Выдан в пользование'
    ws.cell(1, 14).fill = fill_title

    ws.column_dimensions[chr(14 + 64)].width = 16
    ws.cell(3, 14).style = 'title'
    ws.cell(3, 14).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 14).value = 'ФИО'
    ws.cell(3, 14).fill = fill_title

    ws.column_dimensions[chr(15 + 64)].width = 16
    ws.cell(3, 15).style = 'title'
    ws.cell(3, 15).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 15).value = 'дата'
    ws.cell(3, 15).fill = fill_title

    ws.column_dimensions[chr(16 + 64)].width = 16
    ws.cell(3, 16).style = 'title'
    ws.cell(3, 16).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(3, 16).value = 'подпись'
    ws.cell(3, 16).fill = fill_title

    for cells in range(1, 17):
        ws.cell(4, cells).style = 'title'
        ws.cell(4, cells).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(4, cells).value = cells
        ws.cell(4, cells).fill = fill_title

    rows = 4

    select_journal = iso_mod.JournalIsolate.query.\
        order_by(iso_mod.JournalIsolate.division.asc()). \
        order_by(iso_mod.JournalIsolate.inspection_date.asc()). \
        filter(and_(iso_mod.JournalIsolate.access_status == current_user.access_user,
                    or_(and_(begin_date <= iso_mod.JournalIsolate.test_date,
                             iso_mod.JournalIsolate.test_date <= end_date),
                        and_(begin_date <= iso_mod.JournalIsolate.inspection_date,
                             iso_mod.JournalIsolate.inspection_date <= end_date)))).\
        order_by(iso_mod.JournalIsolate.test_date.asc()).\
        order_by(iso_mod.JournalIsolate.inspection_date.asc()).\
        all()
    boo = False

    for item in select_journal:
        div_select = div_mod.Division.query.\
            filter(and_(div_mod.Division.division == item.division,
                        div_mod.Division.access_status == current_user.access_user)).\
            first()
        if work_mod.Working.query.filter_by(id_financially_responsible_division=div_select.id).first():
            working = work_mod.Working.query. \
                filter_by(id_financially_responsible_division=div_select.id).first()
            fio = working.fio.split()
            fio_chairman = f'{fio[0]} {fio[1][0]}.{fio[2][0]}.'
        else:
            fio_chairman = 'Не назначен'
        rows += 1
        ws.row_dimensions[rows].height = 50

        ws.cell(rows, 1).style = 'MyStyle'
        ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(rows, 2).style = 'MyStyle'
        ws.cell(rows, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 2).value = item.inventory_number

        ws.cell(rows, 3).style = 'MyStyle'
        ws.cell(rows, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 3).value = item.test_date.strftime("%d.%m.%Y") if item.test_date else \
            item.inspection_date.strftime("%d.%m.%Y")

        ws.cell(rows, 4).style = 'MyStyle'
        ws.cell(rows, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 4).value = item.next_test_date.strftime("%d.%m.%Y") if item.next_test_date else \
            item.next_inspection_date.strftime("%d.%m.%Y")

        ws.cell(rows, 5).style = 'MyStyle'
        ws.cell(rows, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 5).value = item.result_inspection

        ws.cell(rows, 6).style = 'MyStyle'
        ws.cell(rows, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 6).value = str(item.hose_pressure) if item.test_date else '-'

        ws.cell(rows, 7).style = 'MyStyle'
        ws.cell(rows, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 7).value = item.result_hose_pressure if item.test_date else '-'

        ws.cell(rows, 8).style = 'MyStyle'
        ws.cell(rows, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 8).value = '-'
        # ws.cell(rows, 8).value = str(item.carrying_capacity) if item.test_date else '-'

        ws.cell(rows, 9).style = 'MyStyle'
        ws.cell(rows, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 9).value = '-'
        # ws.cell(rows, 9).value = item.result_test_belt if item.test_date else '-'

        ws.cell(rows, 10).style = 'MyStyle'
        ws.cell(rows, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 10).value = str(item.carrying_capacity) if item.test_date else '-'

        ws.cell(rows, 11).style = 'MyStyle'
        ws.cell(rows, 11).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 11).value = item.result_test_rope if item.test_date else '-'

        ws.cell(rows, 12).style = 'MyStyle'
        ws.cell(rows, 12).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 12).value = fio_chairman

        ws.cell(rows, 13).style = 'MyStyle'
        ws.cell(rows, 13).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(rows, 14).style = 'MyStyle'
        ws.cell(rows, 14).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(rows, 15).style = 'MyStyle'
        ws.cell(rows, 15).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(rows, 16).style = 'MyStyle'
        ws.cell(rows, 16).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        boo = True
    if boo:
        date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
        date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
        name_file = 'Журнал осмотра ПШ с ' + begin_date + ' по ' + end_date + ' от ' + str(date_file) + '.xlsx'
        name_file = cf.clear_name_file(name_file)
        href = basedir + '/download/' + name_file
        wb.save(href)

        link_file = down_mod.LinkDownloads(name_file=name_file,
                                           href_file=href,
                                           date_create=date_file_to_base,
                                           description='Журнал ПШ средств',
                                           access_status=current_user.access_user)

        db.session.add(link_file)
        db.session.commit()


def export_act(begin_date, end_date):
    select_journal = iso_mod.JournalIsolate.query.\
        order_by(iso_mod.JournalIsolate.division.asc()). \
        filter(and_(iso_mod.JournalIsolate.access_status == current_user.access_user,
                    begin_date <= iso_mod.JournalIsolate.inspection_date,
                    iso_mod.JournalIsolate.inspection_date <= end_date)).all()

    role = fixt_mod.STDRoleCommissionFixture.query.filter_by(std_role='Председатель комиссии').first()

    subject_commission_chairman = 'Не назначено'
    position_chairman = ''
    fio_chairman = ''
    order_commission = ''

    if fixt_mod.MemberCommissionFixture.query. \
            join(subj_mod.Subject, or_(subj_mod.Subject.access_status == current_user.access_user,
                                       subj_mod.Subject.access_status == 'all')). \
            join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id). \
            join(div_mod.Division, div_mod.Division.id == subj_mod.SubjectDiv.id_division). \
            join(work_mod.Working, work_mod.Working.id_division == div_mod.Division.id). \
            filter(and_(fixt_mod.MemberCommissionFixture.id_member == work_mod.Working.id,
                        fixt_mod.MemberCommissionFixture.id_role == role.id)). \
            first():
        select_chairman = fixt_mod.MemberCommissionFixture.query. \
            join(subj_mod.Subject, or_(subj_mod.Subject.access_status == current_user.access_user,
                                       subj_mod.Subject.access_status == 'all')). \
            join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id). \
            join(div_mod.Division, div_mod.Division.id == subj_mod.SubjectDiv.id_division). \
            join(work_mod.Working, work_mod.Working.id_division == div_mod.Division.id). \
            filter(and_(fixt_mod.MemberCommissionFixture.id_member == work_mod.Working.id,
                        fixt_mod.MemberCommissionFixture.id_role == role.id)). \
            first()
        order_commission = select_chairman.order_commission

        if work_mod.Working.query.filter_by(id=select_chairman.id_member).first():
            working_chairman = work_mod.Working.query.filter_by(id=select_chairman.id_member).first()
            subject_commission_chairman = work_log.ActionWorking.get_subject_working(working_chairman)

            select_position = work_log.ActionWorking.get_position_working(working_chairman, 'Основная')
            position_chairman = select_position.position

            fio = working_chairman.fio.split()
            fio_chairman = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'

    member_commission_show_up = []
    member_commission_show_down = []
    member_commission = fixt_mod.MemberCommissionFixture.query. \
        join(subj_mod.Subject, or_(subj_mod.Subject.access_status == current_user.access_user,
                                   subj_mod.Subject.access_status == 'all')). \
        join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id). \
        join(div_mod.Division, div_mod.Division.id == subj_mod.SubjectDiv.id_division). \
        join(work_mod.Working, work_mod.Working.id_division == div_mod.Division.id). \
        filter(and_(fixt_mod.MemberCommissionFixture.id_member == work_mod.Working.id,
                    fixt_mod.MemberCommissionFixture.id_role != role.id)). \
        all()
    for commission in member_commission:
        print(commission)
        if work_mod.Working.query.filter(work_mod.Working.id == commission.id_member).first():
            select_working = work_mod.Working.query.filter(work_mod.Working.id == commission.id_member).first()
            all_commission_up = []
            commission_working_up = {}
            all_commission_down = []
            commission_working_down = {}

            subject_commission_chairman = 'Не назначено'
            if select_working:
                subject_commission_chairman = work_log.ActionWorking.get_subject_working(select_working)

            print(select_working.fio.split())
            select_position = work_log.ActionWorking.get_position_working(select_working, 'Основная')
            position_commission = select_position.position

            commission_division = div_mod.Division.query. \
                filter(div_mod.Division.id == select_working.id_division).first()
            all_commission_down.append(position_commission + ' ' + commission_division.division)
            all_commission_down.append('\n________________')

            fio = select_working.fio.split()
            all_commission_down.append('\n' + f'{fio[1][0]}.{fio[2][0]}. {fio[0]}')

            commission_working_down['cols_down'] = all_commission_down

            all_commission_up.append('- ' + position_commission + ' ' +
                                     commission_division.division + ' ' +
                                     f'{fio[1][0]}.{fio[2][0]}. {fio[0]}')
            commission_working_up['cols_up'] = all_commission_up
            member_commission_show_up.append(commission_working_up)
            member_commission_show_down.append(commission_working_down)
    month_rus = {1: 'января',
                 2: 'февраля',
                 3: 'марта',
                 4: 'апреля',
                 5: 'мая',
                 6: 'июня',
                 7: 'июля',
                 8: 'августа',
                 9: 'сентября',
                 10: 'октября',
                 11: 'ноября',
                 12: 'декабря'}

    date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_zip = 'испытания ПШ от ' + str(date_file) + '.zip'
    name_file_zip = cf.clear_name_file(name_file_zip)

    href = basedir + '/download/' + name_file_zip
    zip_file = zipfile.ZipFile(basedir + '/download/' + name_file_zip, 'w', zipfile.ZIP_DEFLATED)

    for item in select_journal:
        boo = False
        type_action = 'осмотра'
        date_chairman = item.inspection_date
        show_date = '" ' + str(date_chairman.day) + ' "   ' + \
                    month_rus[date_chairman.month] + '  ' + str(date_chairman.year)
        show_test_date = item.inspection_date.strftime("%d.%m.%Y")
        show_next_test_date = item.next_inspection_date.strftime("%d.%m.%Y")
        if item.test_date:
            type_action = 'испытания'
            date_chairman = item.test_date
            show_date = '" ' + str(date_chairman.day) + ' "   ' + \
                        month_rus[date_chairman.month] + '  ' + str(date_chairman.year)
            show_test_date = item.test_date.strftime("%d.%m.%Y")
            show_next_test_date = item.next_test_date.strftime("%d.%m.%Y")
            boo = True
        name_file_stencil = 'Акт ' + type_action + ' ПШ' + '.docx'
        to_edit = basedir + '/stencil/isolate/' + name_file_stencil
        doc = DocxTemplate(to_edit)
        context = {'subject_commission_chairman': subject_commission_chairman,
                   'position_chairman': position_chairman,
                   'fio_chairman': fio_chairman,
                   'num_act': item.id,
                   'type_action': type_action,
                   'data_chairman': show_date,
                   'inventory_number': item.inventory_number,
                   'order_commission': order_commission,
                   'test_date':  show_test_date,
                   'name_isolate': item.name_isolate,
                   'hose_pressure': item.hose_pressure if boo else '-',
                   'carrying_capacity': item.carrying_capacity if boo else '-',
                   'next_test_date': show_next_test_date,
                   'member_commission_show_up': member_commission_show_up,
                   'member_commission_show_down': member_commission_show_down}
        doc.render(context)
        file_name = basedir + '/for_delete/' + item.name_isolate + ' ' + item.inventory_number + type_action +' ПШ от ' + \
                    show_test_date + '.docx'
        file_name = cf.clear_name_file(file_name)
        doc.save(file_name)
        zip_file.write(file_name)
    zip_file.close()

    link_file = down_mod.LinkDownloads(name_file=name_file_zip,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Акт испытаний ПШ',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()
