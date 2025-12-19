from flask_login import current_user
import random
import calendar
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from sqlalchemy import and_, or_
import datetime
from docx.oxml.ns import qn

from app import db
from config import basedir
import models.downloads_models as down_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log
import models.division_models as div_mod
import models.group_siz_models as siz_mod
import models.in_ikar_models as ikar_mod

alignment_dict = {'justify': WD_PARAGRAPH_ALIGNMENT.JUSTIFY,
                  'center': WD_PARAGRAPH_ALIGNMENT.CENTER,
                  'centre': WD_PARAGRAPH_ALIGNMENT.CENTER,
                  'right': WD_PARAGRAPH_ALIGNMENT.RIGHT,
                  'left': WD_PARAGRAPH_ALIGNMENT.LEFT}

vert_align_dict = {'top': WD_CELL_VERTICAL_ALIGNMENT.TOP,
                   'center': WD_CELL_VERTICAL_ALIGNMENT.CENTER,
                   'bottom': WD_CELL_VERTICAL_ALIGNMENT.BOTTOM}

orientation_dict = {'portrait': WD_ORIENT.PORTRAIT,
                    'landscape': WD_ORIENT.LANDSCAPE}


def add_section(doc, orientation='portrait'):
    current_section = doc.sections[-1]
    new_width, new_height = current_section.page_height, current_section.page_width
    new_section = doc.add_section(WD_SECTION.NEW_PAGE)
    new_section.orientation = orientation_dict.get(orientation.lower())
    new_section.page_width = new_width
    new_section.page_height = new_height
    set_section_uneven(doc=doc)

    return new_section


def add_style(doc, font_name='Franklin Gothic Book', font_size=16, set_bold=False, set_italic=False,
              set_underline=False, set_all_caps=False, style_name='', subscript=False, superscript=False):
    style = doc.styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
    font = style.font
    font.name = font_name
    font.size = Pt(font_size)
    font.bold = set_bold
    font.italic = set_italic
    font.all_caps = set_all_caps
    font.underline = set_underline
    font.subscript = subscript
    font.superscript = superscript


def create_style(document=None):
    # Установка русского языка для всего документа
    element = document.settings.element
    lang = element.addchild(qn('w:lang'))
    lang.set(qn('w:val'), 'ru-RU')
    lang.set(qn('w:eastAsia'), 'ru-RU')
    lang.set(qn('w:bidi'), 'ru-RU')

    add_style(document, font_size=20, set_bold=True, style_name='head_1')
    add_style(document, font_size=14, set_bold=True, style_name='head_2')
    add_style(document, font_size=12, set_bold=True, style_name='head_3')
    add_style(document, font_size=11, set_bold=True, set_underline=True, style_name='underline_11_bold')
    add_style(document, font_size=11, set_underline=True, style_name='underline_11')
    add_style(document, font_size=11, style_name='text_11')
    add_style(document, font_size=12, style_name='text_12')
    add_style(document, font_size=11, set_bold=True, style_name='text_11_bold')
    add_style(document, font_size=12, subscript=True, style_name='subscript')
    add_style(document, font_size=12, superscript=True, style_name='superscript')
    add_style(document, font_size=14, style_name='normal_14')

    set_section_uneven(document)


def add_content(doc=None, cell=None, content='', style_name='text_1', space_after=0, line_spacing=1.0, space_before=0,
                align='Center', keep_together=False, keep_with_next=False, page_break_before=False,
                widow_control=False, column_width=3.0, vert_align='Center', new_line=False, par=0):
    if new_line:
        cell.vertical_alignment = vert_align_dict.get(vert_align.lower())
        cell.add_paragraph(content)
        cell.width = column_width * 914400
        paragraph = cell.paragraphs[par]
        paragraph.style = doc.styles[style_name]
    else:
        if cell:
            cell.vertical_alignment = vert_align_dict.get(vert_align.lower())
            cell.text = cell.text + content
            cell.width = column_width * 914400
            paragraph = cell.paragraphs[par]
            paragraph.style = doc.styles[style_name]
        else:
            paragraph = doc.add_paragraph(content)
            paragraph.style = doc.styles[style_name]
    paragraph_format = paragraph.paragraph_format
    paragraph_format.alignment = alignment_dict.get(align.lower())
    paragraph_format.space_before = Pt(space_before)
    paragraph_format.space_after = Pt(space_after)
    paragraph_format.line_spacing = line_spacing
    paragraph_format.keep_together = keep_together
    paragraph_format.keep_with_next = keep_with_next
    paragraph_format.page_break_before = page_break_before
    paragraph_format.widow_control = widow_control


def set_section_uneven(doc, top=1, bottom=1, left=1.5, right=1):
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(top)
        section.bottom_margin = Cm(bottom)
        section.left_margin = Cm(left)
        section.right_margin = Cm(right)


def set_section_even(doc, top=1, bottom=1, left=1, right=1.5):
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(top)
        section.bottom_margin = Cm(bottom)
        section.left_margin = Cm(left)
        section.right_margin = Cm(right)


def export_card_siz():
    if current_user.status_user == 'root':
        select_division = div_mod.Division.query.all()
    else:
        access = current_user.access_user
        select_division = div_mod.Division.query. \
            filter(or_(div_mod.Division.access_status == access,
                       div_mod.Division.access_status == 'all')). \
            all()
    for item_division in select_division:
        select_working = work_mod.Working.query. \
            filter_by(id_division=item_division.id). \
            order_by(work_mod.Working.fio.asc()). \
            all()

        document = Document()
        now = datetime.datetime.now()

        create_style(document=document)
        for item_working in select_working:
            generate_list_one(document=document,
                              item_working=item_working,
                              item_division=item_division)

        date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
        date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
        division_file = item_division.division.replace('"', '')
        name_file = 'Карточки СИЗ ' + division_file + ' ' + current_user.login_user + ' ' + str(date_file) + '.docx'
        href = basedir + '/download/' + name_file
        document.save(href)

        link_file = down_mod.LinkDownloads(name_file=name_file,
                                           href_file=href,
                                           date_create=date_file_to_base,
                                           description='Карточки СИЗ' + item_division.division,
                                           access_status=current_user.access_user)

        db.session.add(link_file)
        db.session.commit()


def generate_list_two(document, item_working):
    table_head_issued = document.add_table(rows=3, cols=10, style='Table Grid')

    a = table_head_issued.cell(0, 0)
    b = table_head_issued.cell(1, 0)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Наименование СИЗ',
                style_name='text_11_bold')
    a = table_head_issued.cell(0, 1)
    b = table_head_issued.cell(1, 1)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Модель, марка, артикул, класс защиты СИЗ, дерматологических СИЗ',
                style_name='text_11_bold')
    a = table_head_issued.cell(0, 2)
    b = table_head_issued.cell(0, 5)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Выдано',
                style_name='text_11_bold')
    a = table_head_issued.cell(0, 6)
    b = table_head_issued.cell(0, 9)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Возвращено <**>',
                style_name='text_11_bold')

    add_content(doc=document,
                cell=table_head_issued.cell(1, 2),
                content='дата',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 3),
                content='кол-во',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 4),
                content='Лично/дозатор <*>',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 5),
                content='подпись получившего СИЗ',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 6),
                content='дата',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 7),
                content='кол-во',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 8),
                content='Подпись сдавшего СИЗ',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 9),
                content='Акт списания (дата, номер)',
                style_name='text_11')

    for i in range(1, 11):
        add_content(doc=document,
                    cell=table_head_issued.cell(2, i - 1),
                    content=str(i),
                    style_name='text_11_bold')
    if item_working.personnel_number:
        select_siz_in_ikar = ikar_mod.InIkar.query. \
            filter(and_(ikar_mod.InIkar.personnel_number == item_working.personnel_number,
                        ikar_mod.InIkar.id_all_siz != None)). \
            order_by(ikar_mod.InIkar.date_is_used_ikar.asc()). \
            all()
        date_now = datetime.datetime.now().date()
        row_num = 2
        for item_siz_ikar in select_siz_in_ikar:
            row_num += 1
            table_head_issued.add_row()
            select_this_all_siz = siz_mod.AllSiz.query.get(item_siz_ikar.id_all_siz)
            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 0),
                        content=select_this_all_siz.siz_name,
                        style_name='text_11')

            certificate_show = ''
            if select_this_all_siz.end_certificate is not None:
                if date_now < select_this_all_siz.end_certificate:
                    certificate_show = select_this_all_siz.certificate
            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 1),
                        content='Сертификат: ' + certificate_show + '\nОТТ: ' + select_this_all_siz.ott,
                        style_name='text_11')
            if item_siz_ikar.date_is_used_ikar:
                test_date = datetime.datetime.strptime(str(item_siz_ikar.date_is_used_ikar),
                                                       '%Y-%m-%d').date()
                date_is_used = test_date.strftime("%d.%m.%Y")
            else:
                date_is_used = ''
            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 2),
                        content=date_is_used,
                        style_name='text_11')
            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 3),
                        content=str(item_siz_ikar.quantity_ikar),
                        style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Защитное средство комбинированного действия',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Твердое туалетное мыло',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Очищающий крем, гель и паста',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Аэрозоль для защиты от гнуса и мошки',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Аэрозоль для защиты от клещей',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Средство после укусов (бальзам)',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        a = table_head_issued.cell(row_num, 0)
        b = table_head_issued.cell(row_num, 9)
        c = a.merge(b)
        add_content(doc=document,
                    cell=c,
                    content='----------------------------\n'
                            '<*> - информация указывается только для дерматологических СИЗ\n'
                            '<**> - информация указывается для всех СИЗ, кроме дерматологических СИЗ и СИЗ '
                            'однократного применения',
                    style_name='text_11_bold')


def generate_list_two_good(document, item_working):
    table_head_issued = document.add_table(rows=3, cols=10, style='Table Grid')

    a = table_head_issued.cell(0, 0)
    b = table_head_issued.cell(1, 0)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Наименование СИЗ',
                style_name='text_11_bold')
    a = table_head_issued.cell(0, 1)
    b = table_head_issued.cell(1, 1)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Модель, марка, артикул, класс защиты СИЗ, дерматологических СИЗ',
                style_name='text_11_bold')
    a = table_head_issued.cell(0, 2)
    b = table_head_issued.cell(0, 5)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Выдано',
                style_name='text_11_bold')
    a = table_head_issued.cell(0, 6)
    b = table_head_issued.cell(0, 9)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Возвращено <**>',
                style_name='text_11_bold')

    add_content(doc=document,
                cell=table_head_issued.cell(1, 2),
                content='дата',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 3),
                content='кол-во',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 4),
                content='Лично/дозатор <*>',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 5),
                content='подпись получившего СИЗ',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 6),
                content='дата',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 7),
                content='кол-во',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 8),
                content='Подпись сдавшего СИЗ',
                style_name='text_11')
    add_content(doc=document,
                cell=table_head_issued.cell(1, 9),
                content='Акт списания (дата, номер)',
                style_name='text_11')

    for i in range(1, 11):
        add_content(doc=document,
                    cell=table_head_issued.cell(2, i - 1),
                    content=str(i),
                    style_name='text_11_bold')
    if item_working.personnel_number:

        select_siz_in_ikar = ikar_mod.InIkar.query. \
            filter(and_(ikar_mod.InIkar.personnel_number == item_working.personnel_number,
                        ikar_mod.InIkar.id_all_siz != None)). \
            order_by(ikar_mod.InIkar.date_is_used_ikar.asc()). \
            all()
        item_siz = []

        position_working = work_log.ActionWorking.get_position_working(item_working, 'Основная')
        if position_working:
            select_group_siz_all = siz_mod.GroupSiz.query.get(position_working.id_group_siz)
            select_group_siz = siz_mod.GroupSiz.query.filter(
                and_(siz_mod.GroupSiz.name_group_siz == select_group_siz_all.name_group_siz,
                     siz_mod.GroupSiz.id_gender == item_working.id_gender_working)).first()
            select_siz_in_group = siz_mod.SizInGroup.query.filter_by(id_group_siz=select_group_siz.id).all()
            if item_working.personnel_number == '19000876':
                print(select_siz_in_group, position_working)
            for item_siz_in_group in select_siz_in_group:
                item_siz.append(item_siz_in_group.id)

        position_working = work_log.ActionWorking.get_position_working(item_working, 'Совмещение')
        if position_working:
            for item_position in position_working:
                select_siz_in_group = siz_mod.SizInGroup.query.filter_by(id_group_siz=item_position.id_group_siz).all()
                if select_siz_in_group:
                    for item_siz_in_group in select_siz_in_group:
                        item_siz.append(item_siz_in_group.id)

        date_now = datetime.datetime.now().date()
        row_num = 2
        for item_now_siz in item_siz:
            row_num += 1
            table_head_issued.add_row()
            select_siz = siz_mod.SizInGroup.query.filter_by(id=item_now_siz).first()
            select_this_all_siz = siz_mod.AllSiz.query.get(select_siz.id_siz)
            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 0),
                        content=select_this_all_siz.siz_name,
                        style_name='text_11')

            certificate_show = ''
            if select_this_all_siz.end_certificate is not None:
                if date_now < select_this_all_siz.end_certificate:
                    certificate_show = select_this_all_siz.certificate
            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 1),
                        content='Сертификат: ' + certificate_show + '\nОТТ: ' + select_this_all_siz.ott,
                        style_name='text_11')

            date_is_used = add_months(date_now, round(-select_siz.term / 2) + random.randrange(2))
            date_is_used = date_is_used.strftime("%d.%m.%Y")

            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 2),
                        content=date_is_used,
                        style_name='text_11')
            add_content(doc=document,
                        cell=table_head_issued.cell(row_num, 3),
                        content=str(select_siz.quantity),
                        style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Защитное средство комбинированного действия',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Твердое туалетное мыло',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Очищающий крем, гель и паста',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Аэрозоль для защиты от гнуса и мошки',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Аэрозоль для защиты от клещей',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 0),
                    content='Средство после укусов (бальзам)',
                    style_name='text_11')
        add_content(doc=document,
                    cell=table_head_issued.cell(row_num, 4),
                    content='Лично',
                    style_name='text_11')

        table_head_issued.add_row()
        row_num += 1
        a = table_head_issued.cell(row_num, 0)
        b = table_head_issued.cell(row_num, 9)
        c = a.merge(b)
        add_content(doc=document,
                    cell=c,
                    content='----------------------------\n'
                            '<*> - информация указывается только для дерматологических СИЗ\n'
                            '<**> - информация указывается для всех СИЗ, кроме дерматологических СИЗ и СИЗ '
                            'однократного применения',
                    style_name='text_11_bold')


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day + + random.randrange(10), calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)


def generate_list_one(document, item_working, item_division):
    select_base_position_type = div_mod.STDPosType.query.filter_by(pos_type='Основная').first()

    select_base_position = div_mod.AllPosition.query. \
        join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == item_working.id). \
        filter(and_(div_mod.AllPosition.id_position_type == select_base_position_type.id,
                    div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position)). \
        first()

    table_head = document.add_table(rows=1, cols=2)
    add_content(doc=document,
                cell=table_head.cell(0, 1),
                content='Приложение №2\n'
                        'к Правилам обеспечения работников\n'
                        'средствами индивидуальной защиты и смывающими средствами,\n'
                        'утвержденным приказом Митруда России\n'
                        'от 29 октября 2021 г. № 766н',
                style_name='underline_11',
                align='left')

    add_content(doc=document,
                content='ЛИЧНАЯ КАРТОЧКА № ' + str(item_working.personnel_number),
                style_name='head_2',
                align='centre')
    add_content(doc=document,
                content='учета выдачи СИЗ',
                style_name='head_2',
                align='centre')

    table_anthropometric = document.add_table(rows=8, cols=5)
    add_content(doc=document,
                cell=table_anthropometric.cell(0, 0),
                content='Фамилия:',
                style_name='text_11',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(0, 1),
                content=item_working.fio.split()[0].strip(),
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(1, 0),
                content='Имя:',
                style_name='text_11',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(1, 1),
                content=item_working.fio.split()[1].strip(),
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(2, 0),
                content='Отчество:',
                style_name='text_11',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(2, 1),
                content=item_working.fio.split()[2].strip(),
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(3, 0),
                content='Табельный номер:',
                style_name='text_11',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(3, 1),
                content=item_working.personnel_number,
                style_name='underline_11_bold',
                align='left')

    add_content(doc=document,
                cell=table_anthropometric.cell(4, 0),
                content='Структурное подразделение:',
                style_name='text_11',
                align='left')
    if div_mod.Division.query.filter_by(id=item_working.id_division).first():
        division = div_mod.Division.query.filter_by(id=item_working.id_division).first()
        show_division = division.division
    else:
        show_division = 'Не назначено'
    add_content(doc=document,
                cell=table_anthropometric.cell(4, 1),
                content=show_division,
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(5, 0),
                content='Профессия (должность)',
                style_name='text_11',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(5, 1),
                content=select_base_position.position if select_base_position else '',
                style_name='underline_11_bold',
                align='left')

    if item_working.date_begin:
        test_date = datetime.datetime.strptime(str(item_working.date_begin), '%Y-%m-%d').date()
        date_begin = test_date.strftime("%d.%m.%Y")
    else:
        date_begin = ''
    add_content(doc=document,
                cell=table_anthropometric.cell(6, 0),
                content='Дата поступления на работу',
                style_name='text_11',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(6, 1),
                content=date_begin,
                style_name='underline_11_bold',
                align='left')

    if item_working.date_change:
        test_date = datetime.datetime.strptime(str(item_working.date_change), '%Y-%m-%d').date()
        date_change = test_date.strftime("%d.%m.%Y")
    else:
        date_change = ''
    add_content(doc=document,
                cell=table_anthropometric.cell(7, 0),
                content='Дата изменения профессии (должности) или перевода в другое структурное подразделение',
                style_name='text_11',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(7, 1),
                content=date_change,
                style_name='underline_11_bold',
                align='left')
    if item_working.id_gender_working:
        gender = work_mod.STDGender.query.filter_by(id=item_working.id_gender_working).first()
        gender_show = gender.gender
    else:
        gender_show = 'Не назначено'
    add_content(doc=document,
                cell=table_anthropometric.cell(0, 3),
                content='Пол',
                style_name='text_11',
                column_width=3,
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(0, 4),
                content=gender_show,
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(1, 3),
                content='Рост',
                style_name='text_11',
                column_width=3,
                align='left')
    clothes = work_log.ActionSTDClothes.get_clothes(id_item=item_working.id_summer_clothes)
    clothes_show = ''
    for i in clothes:
        if i == ';' or i == '-':
            clothes_show += ' '
        else:
            clothes_show += i
    random_height = round(random.uniform(int(clothes_show.split(' ')[0].strip()),
                                         int(clothes_show.split(' ')[1].strip())))
    add_content(doc=document,
                cell=table_anthropometric.cell(1, 4),
                content=str(random_height),
                style_name='underline_11_bold',
                align='left')
    a = table_anthropometric.cell(2, 3)
    b = table_anthropometric.cell(2, 4)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Размер:',
                style_name='text_11_bold')

    add_content(doc=document,
                cell=table_anthropometric.cell(3, 3),
                content='одежды',
                style_name='text_11',
                column_width=3,
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(3, 4),
                content=clothes,
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(4, 3),
                content='обуви',
                style_name='text_11',
                column_width=3,
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(4, 4),
                content=work_log.ActionSTDFootwear.get_footwear(id_item=item_working.id_summer_footwear),
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(5, 3),
                content='головного убора',
                style_name='text_11',
                column_width=3,
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(5, 4),
                content=work_log.ActionSTDHead.get_head(id_item=item_working.id_head_size),
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(6, 3),
                content='СИЗОД:',
                style_name='text_11',
                column_width=3,
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(6, 4),
                content=work_log.ActionSTDGasMask.get_gas_mask(id_item=item_working.id_gas_mask_size),
                style_name='underline_11_bold',
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(7, 3),
                content='СИЗ рук:',
                style_name='text_11',
                column_width=3,
                align='left')
    add_content(doc=document,
                cell=table_anthropometric.cell(7, 4),
                content=work_log.ActionSTDMittens.get_mittens(id_item=item_working.id_mittens),
                style_name='underline_11_bold',
                align='left')

    add_content(doc=document,
                content='',
                style_name='text_11')

    add_content(doc=document,
                content='',
                style_name='text_11')

    table_all_siz = document.add_table(rows=1, cols=4, style='Table Grid')
    add_content(doc=document,
                cell=table_all_siz.cell(0, 0),
                content='Наименование СИЗ',
                column_width=11,
                style_name='text_11_bold')
    add_content(doc=document,
                cell=table_all_siz.cell(0, 1),
                content='Пункт норм',
                column_width=2,
                style_name='text_11_bold')
    add_content(doc=document,
                cell=table_all_siz.cell(0, 2),
                content='Единица измерения, периодичность выдачи',
                column_width=2,
                style_name='text_11_bold')
    add_content(doc=document,
                cell=table_all_siz.cell(0, 3),
                content='Количество на период',
                column_width=4,
                style_name='text_11_bold')

    # основная профессия
    row_num = 1
    if select_base_position:
        table_all_siz.add_row()
        a = table_all_siz.cell(row_num, 0)
        b = table_all_siz.cell(row_num, 3)
        c = a.merge(b)
        add_content(doc=document,
                    cell=c,
                    content=select_base_position.position,
                    style_name='text_11_bold')
        select_siz_in_group = siz_mod.SizInGroup.query. \
            filter(siz_mod.SizInGroup.id_group_siz == select_base_position.id_group_siz). \
            all()
        for item_siz in select_siz_in_group:
            row_num += 1
            item_all_siz = siz_mod.AllSiz.query.get(item_siz.id_siz)
            table_all_siz.add_row()
            add_content(doc=document,
                        cell=table_all_siz.cell(row_num, 0),
                        content=item_all_siz.siz_name,
                        column_width=11,
                        style_name='text_11',
                        align='left')
            add_content(doc=document,
                        cell=table_all_siz.cell(row_num, 1),
                        content=item_siz.paragraph,
                        column_width=2,
                        style_name='text_11')
            select_type = siz_mod.STDType.query.get(item_all_siz.id_type)
            add_content(doc=document,
                        cell=table_all_siz.cell(row_num, 2),
                        content=select_type.type + ',\n1 раз в ' + str(item_siz.term) + ' мес.',
                        column_width=2,
                        style_name='text_11')
            add_content(doc=document,
                        cell=table_all_siz.cell(row_num, 3),
                        content=str(item_siz.quantity) + ' на ' + str(item_siz.term) + ' мес.',
                        column_width=4,
                        style_name='text_11')
    # совмещенная профессия

    select_advanced_position = div_mod.STDPosType.query.filter_by(pos_type='Совмещение').first()

    select_base_position = div_mod.AllPosition.query. \
        join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == item_working.id). \
        filter(and_(div_mod.AllPosition.id_position_type == select_advanced_position.id,
                    div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position)). \
        distinct(div_mod.AllPosition.position). \
        all()
    if select_base_position:
        for item_base_position in select_base_position:
            select_siz_in_group = siz_mod.SizInGroup.query. \
                filter(siz_mod.SizInGroup.id_group_siz == item_base_position.id_group_siz). \
                all()
            if select_siz_in_group:
                row_num += 1
                table_all_siz.add_row()
                a = table_all_siz.cell(row_num, 0)
                b = table_all_siz.cell(row_num, 3)
                c = a.merge(b)
                add_content(doc=document,
                            cell=c,
                            content=item_base_position.position,
                            style_name='text_11_bold')
                for item_siz in select_siz_in_group:
                    row_num += 1
                    item_all_siz = siz_mod.AllSiz.query.get(item_siz.id_siz)
                    table_all_siz.add_row()
                    add_content(doc=document,
                                cell=table_all_siz.cell(row_num, 0),
                                content=item_all_siz.siz_name,
                                column_width=11,
                                style_name='text_11',
                                align='left')
                    add_content(doc=document,
                                cell=table_all_siz.cell(row_num, 1),
                                content=item_siz.paragraph,
                                column_width=2,
                                style_name='text_11')
                    select_type = siz_mod.STDType.query.get(item_all_siz.id_type)
                    add_content(doc=document,
                                cell=table_all_siz.cell(row_num, 2),
                                content=select_type.type + ',\n1 раз в ' + str(item_siz.term) + ' мес.',
                                column_width=2,
                                style_name='text_11')
                    add_content(doc=document,
                                cell=table_all_siz.cell(row_num, 3),
                                content=str(item_siz.quantity) + ' на ' + str(item_siz.term) + ' мес.',
                                column_width=4,
                                style_name='text_11')
    # Дополнительно крема

    table_all_siz.add_row()
    row_num += 1
    a = table_all_siz.cell(row_num, 0)
    b = table_all_siz.cell(row_num, 3)
    c = a.merge(b)
    add_content(doc=document,
                cell=c,
                content='Дополнительно',
                style_name='text_11')

    table_all_siz.add_row()
    row_num += 1
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 0),
                content='Защитное средство комбинированного действия',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 1),
                content='п.2.4',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 2),
                content='Миллилитров 1 раз в 1 месяц',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 3),
                content='100мл. на 1 месяц',
                style_name='text_11')

    table_all_siz.add_row()
    row_num += 1
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 0),
                content='Твердое туалетное мыло',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 1),
                content='п.3.5',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 2),
                content='Грамм 1 раз в 1 месяц',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 3),
                content='300гр. на 1 месяц',
                style_name='text_11')

    table_all_siz.add_row()
    row_num += 1
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 0),
                content='Очищающий крем, гель и паста',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 1),
                content='п.3.5',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 2),
                content='Миллилитров 1 раз в 1 месяц',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 3),
                content='200мл. на 1 месяц',
                style_name='text_11')

    table_all_siz.add_row()
    row_num += 1
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 0),
                content='Аэрозоль для защиты от гнуса и мошки',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 1),
                content='п.11',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 2),
                content='Миллилитров 1 раз на период',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 3),
                content='400мл. на период',
                style_name='text_11')

    table_all_siz.add_row()
    row_num += 1
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 0),
                content='Аэрозоль для защиты от клещей',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 1),
                content='п.11',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 2),
                content='Миллилитров 1 раз на период',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 3),
                content='100мл. на период',
                style_name='text_11')

    table_all_siz.add_row()
    row_num += 1
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 0),
                content='Средство после укусов (бальзам)',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 1),
                content='п.11',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 2),
                content='Миллилитров 1 раз на период',
                style_name='text_11')
    add_content(doc=document,
                cell=table_all_siz.cell(row_num, 3),
                content='100мл. на период',
                style_name='text_11')

    # вывод ответственного за карточку
    show_working = ''
    if work_mod.Working.query. \
            filter_by(id_financially_responsible_division=item_division.id).first():
        select_financially_responsible_division = work_mod.Working.query. \
            filter_by(id_financially_responsible_division=item_division.id).first()
        fio = select_financially_responsible_division.fio.split()
        fio_chairman = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
        if work_log.ActionWorking.get_position_working(select_financially_responsible_division,
                                                       type_position='Основная'):
            select_position = work_log.ActionWorking.get_position_working(select_financially_responsible_division,
                                                                          type_position='Основная')
            show_working = select_position.position + '               ' + fio_chairman
    add_content(doc=document,
                content='',
                style_name='text_11')
    add_content(doc=document,
                content='',
                style_name='text_11')
    add_content(doc=document,
                content='Ответственное лицо за ведение карточек учета выдачи СИЗ',
                style_name='text_11')
    add_content(doc=document,
                content=show_working,
                style_name='text_11')

    # Генерация второй страницы
    add_section(document, 'landscape')

    # generate_list_two(document=document, item_working=item_working)
    generate_list_two_good(document=document, item_working=item_working)

    add_section(document, 'portrait')
