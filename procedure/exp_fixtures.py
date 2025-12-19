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


def progress(rows, index):
    global progress_bar
    progress_bar = round(100 / rows * index)


def export_journal_fixtures(begin_date, end_date):
    export_label(begin_date=begin_date, end_date=end_date)
    export_journal(begin_date=begin_date, end_date=end_date)
    export_act(begin_date=begin_date, end_date=end_date)


def export_list_fixtures():
    wb = oxl.Workbook()
    ws = wb.active
    ws.title = 'Перечень СЗиП'
    xl_style = NamedStyle('NoBorder')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=11,
                         bold=True,
                         italic=False,
                         # vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    wb.add_named_style(xl_style)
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
    fill_title = PatternFill(patternType='solid',
                             fill_type='solid',
                             fgColor=Color('00CADEBA'))

    ws.column_dimensions[chr(1 + 64)].width = 5
    ws.column_dimensions[chr(2 + 64)].width = 20
    ws.column_dimensions[chr(3 + 64)].width = 8
    ws.column_dimensions[chr(4 + 64)].width = 12
    ws.column_dimensions[chr(5 + 64)].width = 16
    ws.column_dimensions[chr(6 + 64)].width = 10

    ws.merge_cells('E1:F1')
    ws.cell(1, 5).style = 'NoBorder'
    ws.cell(1, 5).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(1, 5).value = 'УТВЕРЖДАЮ'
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

    # if fixt_mod.MemberCommissionFixture.query.filter_by(id_role=role.id).first():
    #     select_chairman = fixt_mod.MemberCommissionFixture.query.filter_by(id_role=role.id).first()
    #
    #     working_chairman = work_mod.Working.query.filter_by(id=select_chairman.id_member).first()
    #     subject_commission_chairman = 'Не назначено'
    #     if working_chairman:
    #         subject_commission_chairman = work_log.ActionWorking.get_subject_working(working_chairman)
    #
    #     select_position = work_log.ActionWorking.get_position_working(working_chairman, 'Основная')
    #     position_chairman = select_position.position
    #
    #     fio = working_chairman.fio.split()
    #     fio_chairman = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    #
    # else:
    #     subject_commission_chairman = ''
    #     position_chairman = ''
    #     fio_chairman = ''



    ws.merge_cells('E2:F2')
    ws.cell(2, 5).style = 'NoBorder'
    ws.cell(2, 5).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(2, 5).value = position_chairman
    ws.merge_cells('E3:F3')
    ws.cell(3, 5).style = 'NoBorder'
    ws.cell(3, 5).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(3, 5).value = subject_commission_chairman
    ws.merge_cells('E4:F4')
    ws.cell(4, 5).style = 'NoBorder'
    ws.cell(4, 5).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(4, 5).value = '______________' + fio_chairman
    now_date = datetime.datetime.now()

    ws.merge_cells('E5:F5')
    ws.cell(5, 5).style = 'NoBorder'
    ws.cell(5, 5).alignment = Alignment(horizontal='right', vertical='center', wrap_text=True)
    ws.cell(5, 5).value = '"____" __________ ' + str(now_date.year)

    ws.merge_cells('A7:F7')
    ws.cell(7, 1).style = 'NoBorder'
    ws.cell(7, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(7, 1).value = 'Перечень средств защиты и приспособлений'

    ws.merge_cells('A8:F8')
    ws.cell(8, 1).border = Border(left=None,
                                  right=None,
                                  top=None,
                                  bottom=Side(style='thin'))
    ws.cell(8, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(8, 1).value = subject_commission_chairman

    ws.merge_cells('A9:F9')
    ws.cell(9, 1).style = 'NoBorder'
    ws.cell(9, 1).font = Font(size=8)
    ws.cell(9, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(9, 1).value = '(участок, структурное подразделение)'

    ws.cell(11, 1).style = 'MyStyle'
    ws.cell(11, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 1).value = '№ п/п'
    ws.cell(11, 1).fill = fill_title

    ws.cell(11, 2).style = 'MyStyle'
    ws.cell(11, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 2).value = 'Наименование средств защиты, приспособления'
    ws.cell(11, 2).fill = fill_title

    ws.cell(11, 3).style = 'MyStyle'
    ws.cell(11, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 3).value = 'Инв. (зав.) №'
    ws.cell(11, 3).fill = fill_title

    ws.cell(11, 4).style = 'MyStyle'
    ws.cell(11, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 4).value = 'Дата поступления'
    ws.cell(11, 4).fill = fill_title

    ws.cell(11, 5).style = 'MyStyle'
    ws.cell(11, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 5).value = 'ФИО лица ответственного за исправное состояние приспособления, средств защиты'
    ws.cell(11, 5).fill = fill_title

    ws.cell(11, 6).style = 'MyStyle'
    ws.cell(11, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(11, 6).value = 'Примечание'
    ws.cell(11, 6).fill = fill_title

    select_fixt = fixt_mod.Fixtures.query. \
        order_by(fixt_mod.Fixtures.id_div_fixtures.asc()).filter_by(access_status=current_user.access_user).all()
    num = 1
    for item in select_fixt:
        if work_mod.Working.query.filter_by(id_financially_responsible_division=item.id_div_fixtures).first():
            working = work_mod.Working.query. \
                filter_by(id_financially_responsible_division=item.id_div_fixtures).first()
            fio = working.fio.split()
            fio_chairman = f'{fio[0]} {fio[1][0]}.{fio[2][0]}.'
        else:
            fio_chairman = 'Не назначен'
        ws.cell(num + 11, 1).style = 'MyStyle'
        ws.cell(num + 11, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 1).value = num

        ws.cell(num + 11, 2).style = 'MyStyle'
        ws.cell(num + 11, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        if fixt_mod.STDFormAct.query.filter_by(id=item.form_act).first():
            std_form_act = fixt_mod.STDFormAct.query.filter_by(id=item.form_act).first()
            ws.cell(num + 11, 2).value = item.fixtures + ' ' + str(item.carrying_capacity) + 'кг ' + \
                                         std_form_act.dop_info if std_form_act.dop_info is not None \
                else item.fixtures + ' ' + str(item.carrying_capacity) + 'кг'
        else:
            ws.cell(num + 11, 2).value = item.fixtures + ' ' + str(item.carrying_capacity) + 'кг'

        ws.cell(num + 11, 3).style = 'MyStyle'
        ws.cell(num + 11, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 3).value = item.inventory_number

        ws.cell(num + 11, 4).style = 'MyStyle'
        ws.cell(num + 11, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 4).value = item.begin_date.strftime("%d.%m.%Y")

        ws.cell(num + 11, 5).style = 'MyStyle'
        ws.cell(num + 11, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 5).value = fio_chairman

        ws.cell(num + 11, 6).style = 'MyStyle'
        ws.cell(num + 11, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        num += 1

    select_iso = iso_mod.Isolate.query. \
        order_by(iso_mod.Isolate.id_div_isolate.asc()).filter_by(access_status=current_user.access_user).all()
    for item in select_iso:

        if work_mod.Working.query.filter_by(id_financially_responsible_division=item.id_div_isolate).first():
            working = work_mod.Working.query. \
                filter_by(id_financially_responsible_division=item.id_div_isolate).first()
            fio = working.fio.split()
            fio_chairman = f'{fio[0]} {fio[1][0]}.{fio[2][0]}.'
        else:
            fio_chairman = 'Не назначен'


        ws.cell(num + 11, 1).style = 'MyStyle'
        ws.cell(num + 11, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 1).value = num

        ws.cell(num + 11, 2).style = 'MyStyle'
        ws.cell(num + 11, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 2).value = item.name_isolate

        ws.cell(num + 11, 3).style = 'MyStyle'
        ws.cell(num + 11, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 3).value = item.inventory_number

        ws.cell(num + 11, 4).style = 'MyStyle'
        ws.cell(num + 11, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 4).value = item.begin_date.strftime("%d.%m.%Y")

        ws.cell(num + 11, 5).style = 'MyStyle'
        ws.cell(num + 11, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(num + 11, 5).value = fio_chairman

        ws.cell(num + 11, 6).style = 'MyStyle'
        ws.cell(num + 11, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        num += 1

    col_width = []
    for i in range(len(next(ws.iter_rows()))):
        col_letter = get_column_letter(i + 1)

        col_width.append(ws.column_dimensions[col_letter].width)

    for i, row in enumerate(ws):
        default_height = 5  # Corresponding to font size 12
        if i not in range(1, 9):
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

    date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    name_file_excel = 'Перечень средств ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Перечень средств защиты и приспособлений',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()


def export_act(begin_date, end_date):
    select_journal = fixt_mod.JournalFixtures.query.order_by(fixt_mod.JournalFixtures.division.asc()). \
        filter(and_(fixt_mod.JournalFixtures.access_status == current_user.access_user,
                    begin_date <= fixt_mod.JournalFixtures.test_date,
                    fixt_mod.JournalFixtures.test_date <= end_date)).all()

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
        if work_mod.Working.query.filter(work_mod.Working.id == commission.id_member).first():
            select_working = work_mod.Working.query.filter(work_mod.Working.id == commission.id_member).first()
            all_commission_up = []
            commission_working_up = {}
            all_commission_down = []
            commission_working_down = {}

            subject_commission_chairman = 'Не назначено'
            if select_working:
                subject_commission_chairman = work_log.ActionWorking.get_subject_working(select_working)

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
    name_file_zip = 'испытания от ' + str(date_file) + '.zip'
    href = basedir + '/download/' + name_file_zip
    zip_file = zipfile.ZipFile(basedir + '/download/' + name_file_zip, 'w', zipfile.ZIP_DEFLATED)

    for item in select_journal:
        std_result = fixt_mod.STDResultTest.query.get(item.result_test)
        file = fixt_mod.STDFormAct.query.get(item.form_act)
        if std_result.result_test != 'Эксплуатация запрещена':
            name_file_stencil = file.name_form + '.docx'
            next_test_date = 'не позднее ' + item.next_test_date.strftime("%d.%m.%Y") + 'г.'
        else:
            name_file_stencil = file.name_form + ' (брак).docx'
            next_test_date = 'Утилизировано, не треьуется'
        to_edit = basedir + '/stencil/fixtures/' + name_file_stencil
        date_chairman = item.test_date
        doc = DocxTemplate(to_edit)
        calc_carrying_capacity = int(item.carrying_capacity) * 1.25
        context = {'subject_commission_chairman': subject_commission_chairman,
                   'position_chairman': position_chairman,
                   'fio_chairman': fio_chairman,
                   'num_act': item.id,
                   'data_chairman': '" ' + str(date_chairman.day) + ' "   ' +
                                    month_rus[date_chairman.month] + '  ' + str(date_chairman.year),
                   'inventory_number': item.inventory_number,
                   'order_commission': order_commission,
                   'test_date': item.test_date.strftime("%d.%m.%Y"),
                   'fixtures': item.fixtures,
                   'carrying_capacity': item.carrying_capacity,
                   'calc_carrying_capacity': calc_carrying_capacity,
                   'next_test_date': next_test_date,
                   'member_commission_show_up': member_commission_show_up,
                   'member_commission_show_down': member_commission_show_down}
        doc.render(context)
        file_name = basedir + '/for_delete/' + item.fixtures + ' ' + item.inventory_number + ' испытания от ' + \
                    item.test_date.strftime("%d.%m.%Y") + '.docx'
        doc.save(file_name)
        zip_file.write(file_name)
    zip_file.close()

    link_file = down_mod.LinkDownloads(name_file=name_file_zip,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Акт испытаний',
                                       access_status=current_user.access_user)

    db.session.add(link_file)
    db.session.commit()


def export_journal(begin_date, end_date):
    wb = oxl.Workbook()
    ws = wb.active
    ws.title = 'Испытание'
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
    ws.merge_cells('A1:A2')
    ws.column_dimensions[chr(1 + 64)].width = 6
    ws.cell(1, 1).style = 'title'
    ws.cell(1, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 1).value = '№\nп/п'
    ws.cell(1, 1).fill = fill_title

    ws.merge_cells('B1:B2')
    ws.column_dimensions[chr(2 + 64)].width = 25
    ws.cell(1, 2).style = 'title'
    ws.cell(1, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 2).value = 'Наименование грузоподъемных механизмов и приспособлений, такелажных средств'
    ws.cell(1, 2).fill = fill_title

    ws.merge_cells('C1:C2')
    ws.column_dimensions[chr(3 + 64)].width = 15
    ws.cell(1, 3).style = 'title'
    ws.cell(1, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 3).value = 'Инв.№ или Зав. №'
    ws.cell(1, 3).fill = fill_title

    ws.merge_cells('D1:D2')
    ws.column_dimensions[chr(4 + 64)].width = 17
    ws.cell(1, 4).style = 'title'
    ws.cell(1, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 4).value = 'Грузоподъемность, кг'
    ws.cell(1, 4).fill = fill_title

    ws.merge_cells('E1:E2')
    ws.column_dimensions[chr(5 + 64)].width = 12
    ws.cell(1, 5).style = 'title'
    ws.cell(1, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 5).value = 'Дата последнего испытания'
    ws.cell(1, 5).fill = fill_title

    ws.merge_cells('F1:F2')
    ws.column_dimensions[chr(6 + 64)].width = 18
    ws.cell(1, 6).style = 'title'
    ws.cell(1, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 6).value = 'Причины испытания (осмотра)'
    ws.cell(1, 6).fill = fill_title

    ws.merge_cells('G1:G2')
    ws.column_dimensions[chr(7 + 64)].width = 18
    ws.cell(1, 7).style = 'title'
    ws.cell(1, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 7).value = 'Сведения о произведенных ремонтах с указанием даты'
    ws.cell(1, 7).fill = fill_title

    ws.merge_cells('H1:J1')
    ws.cell(1, 8).style = 'title'
    ws.cell(1, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 8).value = 'Техническое освидетельствование'
    ws.cell(1, 8).fill = fill_title

    ws.column_dimensions[chr(8 + 64)].width = 10
    ws.cell(2, 8).style = 'title'
    ws.cell(2, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 8).value = 'Осмотр'
    ws.cell(2, 8).fill = fill_title

    ws.column_dimensions[chr(9 + 64)].width = 15
    ws.cell(2, 9).style = 'title'
    ws.cell(2, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 9).value = 'Статическое испытание'
    ws.cell(2, 9).fill = fill_title

    ws.column_dimensions[chr(10 + 64)].width = 15
    ws.cell(2, 10).style = 'title'
    ws.cell(2, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 10).value = 'Динамическое испытание'
    ws.cell(2, 10).fill = fill_title

    ws.merge_cells('K1:K2')
    ws.column_dimensions[chr(11 + 64)].width = 17
    ws.cell(1, 11).style = 'title'
    ws.cell(1, 11).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 11).value = 'Дата и результаты испытания (осмотра)'
    ws.cell(1, 11).fill = fill_title

    ws.merge_cells('L1:L2')
    ws.column_dimensions[chr(12 + 64)].width = 17
    ws.cell(1, 12).style = 'title'
    ws.cell(1, 12).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 12).value = 'Дата следующего технического освидетельствования'
    ws.cell(1, 12).fill = fill_title

    ws.merge_cells('M1:N1')
    ws.cell(1, 13).style = 'title'
    ws.cell(1, 14).style = 'title'
    ws.cell(1, 13).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(1, 13).value = 'Председатель комиссии, проводившей испытание (осмотр)'
    ws.cell(1, 13).fill = fill_title

    ws.cell(2, 13).style = 'title'
    ws.column_dimensions[chr(13 + 64)].width = 17
    ws.cell(2, 13).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 13).value = 'Ф.И.О.'
    ws.cell(2, 13).fill = fill_title

    ws.column_dimensions[chr(14 + 64)].width = 17
    ws.cell(2, 14).style = 'title'
    ws.cell(2, 14).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.cell(2, 14).value = 'Подпись'
    ws.cell(2, 14).fill = fill_title

    for cells in range(1, 15):
        ws.cell(3, cells).style = 'title'
        ws.cell(3, cells).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(3, cells).value = cells
        ws.cell(3, cells).fill = fill_title

    rows = 3

    select_journal = fixt_mod.JournalFixtures.query.\
        order_by(fixt_mod.JournalFixtures.division.asc()). \
        order_by(fixt_mod.JournalFixtures.test_date.asc()). \
        filter(and_(fixt_mod.JournalFixtures.access_status == current_user.access_user,
                    begin_date <= fixt_mod.JournalFixtures.test_date,
                    fixt_mod.JournalFixtures.test_date <= end_date)).all()
    role = fixt_mod.STDRoleCommissionFixture.query.filter_by(std_role='Председатель комиссии').first()
    select_chairman = fixt_mod.MemberCommissionFixture.query.\
        filter(and_(fixt_mod.MemberCommissionFixture.id_role == role.id,
                    fixt_mod.MemberCommissionFixture.access_status == current_user.access_user)).first()
    working_chairman = work_mod.Working.query.filter_by(id=select_chairman.id_member).first()
    fio = working_chairman.fio.split()
    fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    boo = False
    for item in select_journal:
        rows += 1
        ws.row_dimensions[rows].height = 50

        ws.cell(rows, 1).style = 'MyStyle'
        ws.cell(rows, 1).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        ws.cell(rows, 2).style = 'MyStyle'
        ws.cell(rows, 2).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 2).value = item.fixtures

        ws.cell(rows, 3).style = 'MyStyle'
        ws.cell(rows, 3).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 3).value = item.inventory_number

        if fixt_mod.STDFormAct.query.filter_by(id=item.form_act).first():
            std_form = fixt_mod.STDFormAct.query.filter_by(id=item.form_act).first()
            if std_form.dop_info:
                fixtrures_capacity_show = str(item.carrying_capacity) + ' кг ' + std_form.dop_info
            else:
                fixtrures_capacity_show = str(item.carrying_capacity) + ' кг '
        else:
            fixtrures_capacity_show = str(item.carrying_capacity) + ' кг'
        ws.cell(rows, 4).style = 'MyStyle'
        ws.cell(rows, 4).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 4).value = fixtrures_capacity_show

        ws.cell(rows, 5).style = 'MyStyle'
        ws.cell(rows, 5).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 5).value = item.previous_test_date.strftime("%d.%m.%Y") \
            if item.previous_test_date and item.previous_test_date.strftime("%d.%m.%Y") != '01.01.1970' else '-'

        ws.cell(rows, 6).style = 'MyStyle'
        ws.cell(rows, 6).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 6).value = item.test_reason

        ws.cell(rows, 7).style = 'MyStyle'
        ws.cell(rows, 7).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 7).value = item.production_repairs

        ws.cell(rows, 8).style = 'MyStyle'
        ws.cell(rows, 8).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 8).value = item.inspection

        ws.cell(rows, 9).style = 'MyStyle'
        ws.cell(rows, 9).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 9).value = item.static_test

        ws.cell(rows, 10).style = 'MyStyle'
        ws.cell(rows, 10).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 10).value = item.dynamic_test

        std_result = fixt_mod.STDResultTest.query.get(item.result_test)
        ws.cell(rows, 11).style = 'MyStyle'
        ws.cell(rows, 11).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 11).value = item.test_date.strftime("%d.%m.%Y") + ' ' + std_result.result_test

        ws.cell(rows, 12).style = 'MyStyle'
        ws.cell(rows, 12).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 12).value = item.next_test_date.strftime("%d.%m.%Y")

        ws.cell(rows, 13).style = 'MyStyle'
        ws.cell(rows, 13).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.cell(rows, 13).value = fio_show

        ws.cell(rows, 14).style = 'MyStyle'
        ws.cell(rows, 14).alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

        boo = True
    if boo:
        date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
        date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
        name_file_excel = 'Журнал осмотра инвентаря с ' + begin_date + ' по ' + end_date + ' от ' + str(date_file) + \
                          '.xlsx'
        name_file_excel = cf.clear_name_file(name_file_excel)
        href = basedir + '/download/' + name_file_excel
        wb.save(href)
        #
        link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                           href_file=href,
                                           date_create=date_file_to_base,
                                           description='Журнал такелажных средств',
                                           access_status=current_user.access_user)

        db.session.add(link_file)
        db.session.commit()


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

    select_journal = fixt_mod.JournalFixtures.query.order_by(fixt_mod.JournalFixtures.division.asc()). \
        filter(and_(fixt_mod.JournalFixtures.access_status == current_user.access_user,
                    begin_date <= fixt_mod.JournalFixtures.test_date,
                    fixt_mod.JournalFixtures.test_date <= end_date)).all()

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
        if 'стеллаж' in select_journal[i].fixtures.lower():
            fixtrures_capacity_show = str(select_journal[i].carrying_capacity) + ' кг (на 1 ячейку)'
        else:
            fixtrures_capacity_show = str(select_journal[i].carrying_capacity) + ' кг'
        line1 = select_journal[i].division + '\n'
        line2 = select_journal[i].fixtures + '\n'
        line3 = 'Инв.№ ' + select_journal[i].inventory_number + '\n'
        line4 = 'Допустимая нагрузка: ' + fixtrures_capacity_show + '\n'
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
            if 'стеллаж' in select_journal[i + 1].fixtures.lower():
                fixtrures_capacity_show = str(select_journal[i + 1].carrying_capacity) + ' кг (на 1 ячейку)'
            else:
                fixtrures_capacity_show = str(select_journal[i + 1].carrying_capacity) + ' кг'
            line1 = select_journal[i + 1].division + '\n'
            line2 = select_journal[i + 1].fixtures + '\n'
            line3 = 'Инв.№ ' + select_journal[i + 1].inventory_number + '\n'
            line4 = 'Допустимая нагрузка: ' + fixtrures_capacity_show + '\n'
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
        name_file = 'Бирки инвентаря с ' + begin_date + ' по ' + end_date + ' от ' + str(date_file) + '.xlsx'
        name_file = cf.clear_name_file(name_file)
        href = basedir + '/download/' + name_file
        wb.save(href)

        link_file = down_mod.LinkDownloads(name_file=name_file,
                                           href_file=href,
                                           date_create=date_file_to_base,
                                           description='Бирки инвентаря',
                                           access_status=current_user.access_user)

        db.session.add(link_file)
        db.session.commit()

