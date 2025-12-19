from docx.oxml.ns import qn
from flask_login import current_user
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_ORIENTATION
from docx.enum.style import WD_STYLE_TYPE
from sqlalchemy import and_
import datetime

from app import db
from config import basedir
import procedure.clear_name_file as cf
import models.downloads_models as down_mod
import models.programme_learning_models as prog_mod
import models.instruction_models as inst_mod
import models.subject_models as subj_mod
import models.working_models as work_mod
import models.division_models as div_mod

alignment_dict = {'justify': WD_PARAGRAPH_ALIGNMENT.JUSTIFY,
                  'center': WD_PARAGRAPH_ALIGNMENT.CENTER,
                  'centre': WD_PARAGRAPH_ALIGNMENT.CENTER,
                  'right': WD_PARAGRAPH_ALIGNMENT.RIGHT,
                  'left': WD_PARAGRAPH_ALIGNMENT.LEFT}

vert_align_dict = {'top': WD_CELL_VERTICAL_ALIGNMENT.TOP,
                   'center': WD_CELL_VERTICAL_ALIGNMENT.CENTER,
                   'bottom': WD_CELL_VERTICAL_ALIGNMENT.BOTTOM}

orientation_dict = {'portrait': WD_ORIENTATION.PORTRAIT,
                    'landscape': WD_ORIENTATION.LANDSCAPE}


def add_logo(doc, path, align='center', width=16.2, height=2.0):
    doc.add_picture(path, width=Cm(width), height=Cm(height))
    last_paragraph = doc.paragraphs[-1]
    last_paragraph.alignment = alignment_dict[align]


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
            cell.text = cell.text + str(content)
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


def set_section_uneven(doc, top=1, bottom=1, left=2.5, right=1):
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(top)
        section.bottom_margin = Cm(bottom)
        section.left_margin = Cm(left)
        section.right_margin = Cm(right)


def set_section_even(doc, top=1, bottom=1, left=1, right=2.5):
    sections = doc.sections
    for section in sections:
        section.top_margin = Cm(top)
        section.bottom_margin = Cm(bottom)
        section.left_margin = Cm(left)
        section.right_margin = Cm(right)


def create_style(document=None):
    # Установка русского языка для всего документа
    element = document.settings.element
    # lang = element.addchild(qn('w:lang'))
    # lang.set(qn('w:val'), 'ru-RU')
    # lang.set(qn('w:eastAsia'), 'ru-RU')
    # lang.set(qn('w:bidi'), 'ru-RU')

    add_style(document, font_size=20, set_bold=True, style_name='head_1')
    add_style(document, font_size=14, set_bold=True, style_name='head_2')
    add_style(document, font_size=12, set_bold=True, style_name='head_3')
    add_style(document, font_size=12, set_bold=True, set_underline=True, style_name='underline')
    add_style(document, font_size=11, set_underline=True, style_name='underline_11')
    add_style(document, font_size=11, style_name='text_1')
    add_style(document, font_size=12, style_name='text_12')
    add_style(document, font_size=11, set_bold=True, style_name='text_11_bold')
    add_style(document, font_size=12, subscript=True, style_name='subscript')
    add_style(document, font_size=12, superscript=True, style_name='superscript')
    add_style(document, font_size=14, style_name='normal_14')

    set_section_uneven(document)

    add_logo(document, basedir + '/static/png/label.png', 'center', 16.37, 1.55)


def export_programme_learning():
    list_type = ('Обучение', 'Инструктаж')
    select_object = subj_mod.Subject.query.filter_by(access_status=current_user.access_user).all()
    for item_subject in select_object:
        for item_type in list_type:
            document = Document()
            now = datetime.datetime.now()

            create_style(document=document)
            for i in range(14):
                add_content(doc=document, align='Center', style_name='head_2')
            if item_type == 'Обучение':
                add_content(doc=document,
                            content='Программы обучения по охране труда для работников\nБ - безопасным методам и '
                                    'приемам выполнения работ при воздействии вредных и (или) опасных производственных '
                                    'факторов, источников опасности, идентифицированных в рамках специальной оценки '
                                    'условий труда и оценки профессиональных рисков;\nВ - безопасным методам и приемам '
                                    'выполнения работ повышенной опасности, к которым предъявляются дополнительные '
                                    'требования в соответствии с нормативными правовыми актами, содержащими '
                                    'государственные нормативные требования охраны труда;\nоказание первой помощи пострадавшим;'
                                    '\nиспользованию и применению СИЗ\n' + item_subject.name_subject,
                            style_name='head_1',
                            align='Center',
                            line_spacing=1.5)
            if item_type == 'Инструктаж':
                add_content(doc=document,
                            content='Программы первичного (повторного) инструктажа на рабочем месте '
                                    'по охране труда для работников\nБ - безопасным методам и '
                                    'приемам выполнения работ при воздействии вредных и (или) опасных производственных '
                                    'факторов, источников опасности, идентифицированных в рамках специальной оценки '
                                    'условий труда и оценки профессиональных рисков;\nВ - безопасным методам и приемам '
                                    'выполнения работ повышенной опасности, к которым предъявляются дополнительные '
                                    'требования в соответствии с нормативными правовыми актами, содержащими '
                                    'государственные нормативные требования охраны труда;\nоказание первой помощи пострадавшим;'
                                    '\nиспользованию и применению СИЗ\n' + item_subject.name_subject,
                            style_name='head_1',
                            align='Center',
                            line_spacing=1.5)

            for i in range(5):
                add_content(doc=document, align='Center', style_name='head_2')

            add_content(doc=document,
                        content=item_subject.name_city + ' ' + str(now.year),
                        style_name='head_2')

            document.add_page_break()
            document.add_page_break()


            select_main, select_combined, select_third_party, table_main, table_combined, table_third_party = \
                head_list_programme(document=document, type_programme=item_type, subject=item_subject)

            document.add_page_break()
            boo = False
            if select_main or select_combined or select_third_party:
                boo = True

            if select_main:
                body_programme(document=document, select=select_main, head_table=table_main, item_type=item_type)
            if select_combined:
                body_programme(document=document, select=select_combined, head_table=table_combined, item_type=item_type)
            if select_third_party:
                body_programme(document=document, select=select_third_party, head_table=table_third_party, item_type=item_type)

            if boo:
                date_file_to_base = datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S")
                date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")

                name_type_file = ''
                if item_type == 'Обучение':
                    name_type_file = ' обучения '
                if item_type == 'Инструктаж':
                    name_type_file = ' инструктажа '

                name_file = 'Программы' + name_type_file + item_subject.name_subject + ' ' + \
                            current_user.login_user + ' ' + str(date_file) + '.docx'
                name_file = cf.clear_name_file(name_file)

                href = basedir + '/download/' + name_file

                document.save(href)

                link_file = down_mod.LinkDownloads(name_file=name_file,
                                                   href_file=href,
                                                   date_create=date_file_to_base,
                                                   description='Программы',
                                                   access_status=current_user.access_user)

                db.session.add(link_file)
                db.session.commit()


def head_list_programme(document=None, type_programme='Обучение', subject=None):
    if type_programme == 'Обучение':
        add_content(doc=document,
                    content='\tПеречень программ обучения по охране труда.',
                    style_name='normal_14',
                    align='Left')
    else:
        add_content(doc=document,
                    content='\tПеречень программ первичного (повторного) инструктажа на рабочем месте по охране труда.',
                    style_name='normal_14',
                    align='Left')
    select_type_programme = prog_mod.STDTypeProgramme.query.filter_by(type_programme=type_programme).first()
    kind_programme = prog_mod.STDKindProgramme.query.filter_by(kind_programme='Основная').first()

    select_main = select_programme(select_type_programme=select_type_programme, kind_programme=kind_programme,
                                   subject=subject)

    table_main = document.add_table(rows=1, cols=4, style='Table Grid')
    list_programme(document=document, table=table_main, select=select_main)

    for i in range(2):
        add_content(doc=document, align='Center', style_name='head_2')

    if type_programme == 'Обучение':
        add_content(doc=document,
                    content='\tПеречень программ обучения по охране труда (по совмещенным профессиям).',
                    style_name='normal_14',
                    align='Left')
    else:
        add_content(doc=document,
                    content='\tПеречень программ первичного (повторного) инструктажа на рабочем месте по охране труда '
                            '(по совмещенным профессиям).',
                    style_name='normal_14',
                    align='Left')

    kind_programme = prog_mod.STDKindProgramme.query.filter_by(kind_programme='Совмещение').first()

    select_combined = select_programme(select_type_programme=select_type_programme, kind_programme=kind_programme,
                                       subject=subject)

    table_combined = document.add_table(rows=1, cols=4, style='Table Grid')
    list_programme(document=document, table=table_combined, select=select_combined)

    kind_programme = prog_mod.STDKindProgramme.query.filter_by(kind_programme='Сторонние').first()
    table_third_party = None

    select_third_party = select_programme(select_type_programme=select_type_programme,
                                          kind_programme=kind_programme, subject=subject)
    if select_third_party:
        for i in range(2):
            add_content(doc=document, align='Center', style_name='head_2')
    else:
        select_third_party = None

    if type_programme == 'Обучение' and select_third_party:
        add_content(doc=document,
                    content='\tПеречень программ обучения по охране труда для командированных.',
                    style_name='normal_14',
                    align='Left')
        table_third_party = document.add_table(rows=1, cols=4, style='Table Grid')
        list_programme(document=document, table=table_third_party, select=select_third_party)

    elif type_programme == 'Инструктаж' and select_third_party:
        add_content(doc=document,
                    content='\tПеречень программ первичного (повторного) инструктажа на рабочем месте по охране труда '
                            'для командированных.',
                    style_name='normal_14',
                    align='Left')
        table_third_party = document.add_table(rows=1, cols=4, style='Table Grid')
        list_programme(document=document, table=table_third_party, select=select_third_party)

    return select_main, select_combined, select_third_party, table_main, table_combined, table_third_party


def select_programme(select_type_programme=None, kind_programme=None, subject=None):
    select_main = prog_mod.ProgrammeLearning.query. \
        filter(and_(prog_mod.ProgrammeLearning.access_status == current_user.access_user,
                    prog_mod.ProgrammeLearning.id_type_programme == select_type_programme.id,
                    prog_mod.ProgrammeLearning.id_kind_programme == kind_programme.id,
                    prog_mod.ProgrammeLearning.id_subject == subject.id)). \
        order_by(prog_mod.ProgrammeLearning.index_programme.asc()).all()
    return select_main


def list_programme(document=None, table=None, select=None):
    add_content(doc=document,
                cell=table.cell(0, 0),
                content='№ п/п',
                column_width=1.2,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(0, 1),
                content='Наименование программы',
                column_width=11,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(0, 2),
                content='Количество часов',
                column_width=2,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(0, 3),
                content='Стр. №',
                column_width=1.8,
                style_name='head_3')

    row_num = 0
    for item in select:
        row_num += 1
        table.add_row()
        content = 'Программа ' + item.name_programme + ' №' + str(item.index_programme)
        add_content(doc=document,
                    cell=table.cell(row_num, 0),
                    content=str(row_num),
                    column_width=1.2,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 1),
                    content=content,
                    align='left',
                    column_width=11,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 2),
                    content='',
                    column_width=2.2,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 3),
                    content='',
                    column_width=2.2,
                    style_name='head_3')


# def body_programme_learning(document=None, select=None, head_table=None):
#     row_time = 0
#     for item_prog in select:
#         time_prog = 0
#
#         create_head_body_programme(document=document, item_prog=item_prog)
#
#         row_num = 0
#         table = document.add_table(rows=1, cols=4, style='Table Grid')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 0),
#                     content='№ п/п',
#                     column_width=1,
#                     style_name='head_3')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 1),
#                     content='Наименование нормативного документа (инструкции)',
#                     column_width=8,
#                     style_name='head_3')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 2),
#                     content='Обозначение нормативного документа (инструкции)',
#                     column_width=5,
#                     style_name='head_3')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 3),
#                     content='Количество часов',
#                     column_width=1.8,
#                     style_name='head_3')
#         table.add_row()
#         row_num += 1
#
#         add_content(doc=document,
#                     cell=table.cell(row_num, 0),
#                     content='1',
#                     column_width=1,
#                     style_name='head_3')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 1),
#                     content='2',
#                     column_width=8,
#                     style_name='head_3')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 2),
#                     content='3',
#                     column_width=5,
#                     style_name='head_3')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 3),
#                     content='4',
#                     column_width=1.8,
#                     style_name='head_3')
#
#         select_theme = inst_mod.STDThemeInstWPD.query.\
#             order_by(inst_mod.STDThemeInstWPD.index_theme.asc()).all()
#
#         select_list_inst_prog = prog_mod.TimeInstructionInTheme.query.filter_by(id_programme=item_prog.id).all()
#
#         time_prog = 0
#         for item_inst in select_list_inst_prog:
#             if item_inst.time_in_lesson:
#                 time_prog += item_inst.time_in_lesson
#         time_two_theme = 0
#         time_three_theme = 0
#         time_four_theme = 0
#         for item_theme in select_theme:
#             select_inst = inst_mod.InstructionWPD.query. \
#                 filter(prog_mod.TimeInstructionInTheme.id_programme == item_prog.id). \
#                 join(prog_mod.TimeInstructionInTheme, inst_mod.InstructionWPD.id ==
#                      prog_mod.TimeInstructionInTheme.id_instruction). \
#                 filter(inst_mod.InstructionWPD.id_theme_instruction == item_theme.id). \
#                 order_by(inst_mod.InstructionWPD.id_type_instruction.desc(),
#                          inst_mod.InstructionWPD.index_instruction.asc()).all()
#
#             select_time_programme = prog_mod.ThemeInProgramme.query.\
#                 filter(and_(prog_mod.ThemeInProgramme.id_std_theme_inst_wpd == item_theme.id,
#                             prog_mod.ThemeInProgramme.id_programme_learning == item_prog.id)).first()
#
#             table.add_row()
#             row_num += 1
#             a = table.cell(row_num, 0)
#             b = table.cell(row_num, 2)
#             c = a.merge(b)
#             add_content(doc=document,
#                         cell=c,
#                         content=str(item_theme.index_theme)+'. '+item_theme.theme_instruction,
#                         column_width=1.8,
#                         style_name='head_3')
#             if select_time_programme:
#                 time_theme = 0
#                 if select_time_programme.time_in_theme is not None:
#                     time_theme = str(select_time_programme.time_in_theme) + \
#                                  'ч.\n(' + str(select_time_programme.time_in_theme*60) + ' мин)'
#             else:
#                 time_theme = 0
#                 for item_for_time in select_inst:
#                     inst_in_prog = prog_mod.TimeInstructionInTheme.query.\
#                         filter(and_(prog_mod.TimeInstructionInTheme.id_instruction == item_for_time.id,
#                                     prog_mod.TimeInstructionInTheme.id_programme == item_prog.id)).\
#                         join(inst_mod.InstructionWPD, inst_mod.InstructionWPD.id_theme_instruction == item_theme.id). \
#                         first()
#                     time_theme = time_theme + inst_in_prog.time_in_lesson
#                 time_theme = str(round(time_theme / 60, 2)) \
#                                  + 'ч.\n(' + \
#                                  str(time_theme) \
#                                  + ' мин)'
#
#             add_content(doc=document,
#                         cell=table.cell(row_num, 3),
#                         content=time_theme,
#                         column_width=1.8,
#                         style_name='head_3')
#
#             num_inst_in_theme = 0
#         # fill instruction in body
#             for item_inst in select_inst:
#                 table.add_row()
#                 row_num += 1
#                 num_inst_in_theme += 1
#                 inst_in_prog = prog_mod.TimeInstructionInTheme.query.\
#                     filter(and_(prog_mod.TimeInstructionInTheme.id_instruction == item_inst.id,
#                                 prog_mod.TimeInstructionInTheme.id_programme == item_prog.id)).\
#                     first()
#                 add_content(doc=document,
#                             cell=table.cell(row_num, 0),
#                             content=str(item_theme.index_theme)+'.'+str(num_inst_in_theme),
#                             column_width=1,
#                             style_name='text_1')
#                 add_content(doc=document,
#                             cell=table.cell(row_num, 1),
#                             content=item_inst.name_instruction,
#                             column_width=8,
#                             align='left')
#                 add_content(doc=document,
#                             cell=table.cell(row_num, 2),
#                             content=item_inst.index_instruction,
#                             column_width=5)
#                 add_content(doc=document,
#                             cell=table.cell(row_num, 3),
#                             content=str(round(inst_in_prog.time_in_lesson / 60, 2)) + 'ч.\n(' +
#                                     str(inst_in_prog.time_in_lesson) +
#                                     ' мин)' if inst_in_prog.time_in_lesson is not None else 'Не определено',
#                             column_width=1.8)
#         row_time += 1
#         add_content(doc=document,
#                     cell=head_table.cell(row_time, 2),
#                     content=str(round(time_prog / 60, 2)),
#                     column_width=1.8,
#                     style_name='head_3')
#
#         table.add_row()
#         row_num += 1
#         a = table.cell(row_num, 0)
#         b = table.cell(row_num, 2)
#         c = a.merge(b)
#         add_content(doc=document,
#                     cell=c,
#                     content='Итого:',
#                     column_width=1.8,
#                     style_name='head_2',
#                     align='left')
#         add_content(doc=document,
#                     cell=table.cell(row_num, 3),
#                     content=str(round(time_prog / 60, 2)) + ' часов',
#                     column_width=1.8)
#
#         select_member_developer = add_commission(document=document, item_prog=item_prog)
#
#         document.add_page_break()
#
#         # list acquaintance programme learning.......................................................
#         add_content(doc=document,
#                     content='Лист ознакомления с программой №' + str(item_prog.index_programme),
#                     style_name='head_2')
#         add_content(doc=document,
#                     content=item_prog.name_programme,
#                     style_name='head_2')
#
#         add_content(doc=document, align='Center', style_name='head_2')
#
#         list_acquaintance_table(document=document, item_prog=item_prog)
#
#         document.add_page_break()
#
#         # Question create table.......................................................................................
#         table = document.add_table(rows=1, cols=2)
#         select_role = prog_mod.STDRoleCommissionProgramme.query.filter_by(name_role='Утверждает').first()
#         if prog_mod.MemberCommissionProgramme.query. \
#                 filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
#                             prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first():
#             select_member = prog_mod.MemberCommissionProgramme.query. \
#                 filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
#                             prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first()
#
#             if work_mod.Working.query.filter_by(id=select_member.id_member).first():
#                 select_working = work_mod.Working.query.filter_by(id=select_member.id_member).first()
#                 pos_working = work_mod.WorkingPosition.query.filter_by(id_working=select_working.id).first()
#                 pos_select = div_mod.AllPosition.query.filter_by(id=pos_working.id_all_position).first()
#                 pos_show = pos_select.position
#                 div_select = div_mod.Division.query.filter_by(id=select_working.id_division).first()
#                 if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
#                     subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
#                     subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
#                     subj_select_show = subj_select.name_subject
#                 else:
#                     subj_select_show = 'не назначен'
#             else:
#                 pos_show = 'не назначен'
#                 subj_select_show = 'не назначен'
#                 select_working = None
#         else:
#             pos_show = 'не назначен'
#             subj_select_show = 'не назначен'
#             select_working = None
#
#         fill_head(select_working=select_working, document=document, table=table, pos_show=pos_show,
#                   subj_select_show=subj_select_show, cell=1, align='right', content='“УТВЕРЖДАЮ”')
#
#         for i in range(2):
#             add_content(doc=document, align='Center', style_name='head_3')
#
#         add_content(doc=document,
#                     content="Перечень",
#                     style_name='head_3',
#                     align='Center')
#
#         add_content(doc=document,
#                     content='вопросов к программе №' + str(item_prog.index_programme) + ' ' + item_prog.name_programme,
#                     style_name='head_3',
#                     align='Center')
#
#         add_content(doc=document, align='Center', style_name='head_3')
#
#         table = document.add_table(rows=1, cols=2)
#         boo = False
#         select_type_inst = inst_mod.STDTypeInstWPD.query. \
#             filter_by(type_instruction_wpd='Внешние').first()
#
#         select_inst = inst_mod.InstructionWPD.query. \
#             filter(prog_mod.TimeInstructionInTheme.id_programme == item_prog.id). \
#             join(prog_mod.TimeInstructionInTheme, inst_mod.InstructionWPD.id ==
#                  prog_mod.TimeInstructionInTheme.id_instruction). \
#             filter(inst_mod.InstructionWPD.id_type_instruction != select_type_inst.id). \
#             order_by(inst_mod.InstructionWPD.id_type_instruction.desc(),
#                      inst_mod.InstructionWPD.index_instruction.asc()).all()
#         row_num = 0
#         for item_inst in select_inst:
#             select_question = inst_mod.QuestionInstruction.query.filter_by(id_instruction=item_inst.id).all()
#             for item_question in select_question:
#                 if boo:
#                     table.add_row()
#                     row_num += 1
#                 else:
#                     boo = True
#                 add_content(doc=document,
#                             cell=table.cell(row_num, 0),
#                             content=str(row_num + 1),
#                             column_width=1,
#                             style_name='text_1')
#                 add_content(doc=document,
#                             align='left',
#                             cell=table.cell(row_num, 1),
#                             content=item_question.question + ' ' + str(item_inst.index_instruction),
#                             column_width=10.8,
#                             style_name='text_1')
#
#         for i in range(3):
#             add_content(doc=document, align='Center', style_name='head_3')
#
#         table = document.add_table(rows=1, cols=3)
#         a = table.cell(0, 0)
#         b = table.cell(0, 1)
#         c = a.merge(b)
#         add_content(doc=document,
#                     cell=c,
#                     content='ВОПРОСЫ РАЗРАБОТАНЫ:',
#                     column_width=1.8,
#                     style_name='text_11_bold',
#                     align='left')
#         row_num = 0
#         if select_member_developer:
#             for item_member in select_member_developer:
#                 select_working = work_mod.Working.query.filter_by(id=item_member.id_member).all()
#                 for item_working in select_working:
#                     table.add_row()
#                     row_num += 1
#                     pos_working = work_mod.WorkingPosition.query.filter_by(id_working=item_working.id).first()
#                     pos_select = div_mod.AllPosition.query.filter_by(id=pos_working.id_all_position).first()
#                     pos_show = pos_select.position
#                     div_select = div_mod.Division.query.filter_by(id=item_working.id_division).first()
#                     if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
#                         subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
#                         subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
#                         subj_select_show = subj_select.name_subject
#                     else:
#                         subj_select_show = ''
#
#                     fill_commission(select_working=item_working, document=document, table=table, pos_show=pos_show,
#                                     subj_select_show=subj_select_show, row_num=row_num)
#
#         document.add_page_break()
#
#         # list acquaintance programme learning.......................................................
#         add_content(doc=document,
#                     content='Лист ознакомления с перечнем вопросов к программе №' + str(item_prog.index_programme),
#                     style_name='head_2')
#         add_content(doc=document,
#                     content=item_prog.name_programme,
#                     style_name='head_2')
#
#         add_content(doc=document, align='Center', style_name='head_2')
#
#         list_acquaintance_table(document=document, item_prog=item_prog)
#
#         document.add_page_break()


def body_programme(document=None, select=None, head_table=None, item_type=None):
    row_time = 0
    for item_prog in select:

        create_head_body_programme(document=document, item_prog=item_prog, item_type=item_type)

        row_num = 0
        table = document.add_table(rows=1, cols=5, style='Table Grid')
        add_content(doc=document,
                    cell=table.cell(row_num, 0),
                    content='№ п/п',
                    column_width=1,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 1),
                    content='Тема',
                    column_width=4,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 2),
                    content='Наименование нормативного документа (инструкции)',
                    column_width=6,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 3),
                    content='Обозначение нормативного документа (инструкции)',
                    column_width=4,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 4),
                    content='Количество часов',
                    column_width=1.8,
                    style_name='head_3')
        table.add_row()
        row_num += 1
        add_content(doc=document,
                    cell=table.cell(row_num, 0),
                    content='1',
                    column_width=1,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 1),
                    content='2',
                    column_width=8,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 2),
                    content='3',
                    column_width=5,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 3),
                    content='4',
                    column_width=1.8,
                    style_name='head_3')
        add_content(doc=document,
                    cell=table.cell(row_num, 4),
                    content='5',
                    column_width=1.8,
                    style_name='head_3')

        # select_std_theme = inst_mod.STDThemeInstWPD.query.\
        #     join(prog_mod.ThemeInProgramme, prog_mod.ThemeInProgramme.id_programme_learning == item_prog.id).\
        #     filter(inst_mod.STDThemeInstWPD.id == prog_mod.ThemeInProgramme.id_std_theme_inst_wpd).\
        #     order_by(inst_mod.STDThemeInstWPD.index_theme.asc()).all()

        select_list_theme_prog = prog_mod.ThemeInProgramme.query.\
            filter_by(id_programme_learning=item_prog.id). \
            join(inst_mod.STDThemeInstWPD).\
            order_by(inst_mod.STDThemeInstWPD.index_theme.asc()).\
            all()
        time_prog = 0
        for item_theme_in_programme in select_list_theme_prog:
            if item_theme_in_programme.time_in_theme:
                time_prog += item_theme_in_programme.time_in_theme

        num_theme = 0
        for item_theme in select_list_theme_prog:
            prev_row = row_num + 1
            num_theme += 1

            select_list_inst_prog = prog_mod.TimeInstructionInTheme.query.\
                filter(prog_mod.TimeInstructionInTheme.id_theme_in_programme == item_theme.id).\
                all()

            for item_inst in select_list_inst_prog:
                table.add_row()
                row_num += 1
                inst = inst_mod.InstructionWPD.query.filter_by(id=item_inst.id_instruction).first()
                add_content(doc=document,
                            cell=table.cell(row_num, 2),
                            content=inst.name_instruction,
                            column_width=8,
                            align='left')
                add_content(doc=document,
                            cell=table.cell(row_num, 3),
                            content=inst.index_instruction,
                            column_width=5)
                add_content(doc=document,
                            cell=table.cell(row_num, 4),
                            content=str(round(item_inst.time_in_lesson / 60, 2)) + 'ч.\n(' +
                                    str(item_inst.time_in_lesson) +
                                    ' мин)' if item_inst.time_in_lesson is not None else 'Не определено',
                            column_width=1.8)

            if row_num - prev_row > 0:
                a = table.cell(prev_row, 1)
                b = table.cell(row_num, 1)
                c = a.merge(b)
            else:
                c = table.cell(row_num, 1)
            select_std_theme = inst_mod.STDThemeInstWPD.query.\
                filter(inst_mod.STDThemeInstWPD.id == item_theme.id_std_theme_inst_wpd).\
                first()
            add_content(doc=document,
                        cell=c,
                        content=select_std_theme.theme_instruction,
                        column_width=1.8,
                        style_name='text_1',
                        align='left')

            if row_num - prev_row > 0:
                a = table.cell(prev_row, 0)
                b = table.cell(row_num, 0)
                c = a.merge(b)
            else:
                c = table.cell(row_num, 0)

            add_content(doc=document,
                        cell=c,
                        content=str(num_theme),
                        column_width=1,
                        style_name='text_1')

        row_time += 1
        add_content(doc=document,
                    cell=head_table.cell(row_time, 2),
                    content=str(round(time_prog, 2)),
                    column_width=1.8,
                    style_name='head_3')

        table.add_row()
        row_num += 1
        a = table.cell(row_num, 0)
        b = table.cell(row_num, 3)
        c = a.merge(b)
        add_content(doc=document,
                    cell=c,
                    content='Итого:',
                    column_width=1.8,
                    style_name='head_2',
                    align='left')
        add_content(doc=document,
                    cell=table.cell(row_num, 4),
                    content=str(round(time_prog, 2)) + ' часов',
                    column_width=1.8)

        select_member_developer = add_commission(document=document, item_prog=item_prog)

        document.add_page_break()

        # list acquaintance programme learning.......................................................
        add_content(doc=document,
                    content='Лист ознакомления с программой №' + str(item_prog.index_programme),
                    style_name='head_2')
        add_content(doc=document,
                    content=item_prog.name_programme,
                    style_name='head_2')

        add_content(doc=document, align='Center', style_name='head_2')

        list_acquaintance_table(document=document, item_prog=item_prog)

        document.add_page_break()
        if item_type == 'Обучение':
            table = document.add_table(rows=1, cols=2)
            select_role = prog_mod.STDRoleCommissionProgramme.query.filter_by(name_role='Утверждает').first()
            if prog_mod.MemberCommissionProgramme.query. \
                    filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                                prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first():
                select_member = prog_mod.MemberCommissionProgramme.query. \
                    filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                                prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first()

                if work_mod.Working.query.filter_by(id=select_member.id_member).first():
                    select_working = work_mod.Working.query.filter_by(id=select_member.id_member).first()
                    pos_working = work_mod.WorkingPosition.query.filter_by(id_working=select_working.id).first()
                    pos_select = div_mod.AllPosition.query.filter_by(id=pos_working.id_all_position).first()
                    pos_show = pos_select.position
                    div_select = div_mod.Division.query.filter_by(id=select_working.id_division).first()
                    if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
                        subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
                        subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
                        subj_select_show = subj_select.name_subject
                    else:
                        subj_select_show = 'не назначен'
                else:
                    pos_show = 'не назначен'
                    subj_select_show = 'не назначен'
                    select_working = None
            else:
                pos_show = 'не назначен'
                subj_select_show = 'не назначен'
                select_working = None

            fill_head(select_working=select_working, document=document, table=table, pos_show=pos_show,
                      subj_select_show=subj_select_show, cell=1, align='right', content='“УТВЕРЖДАЮ”')

            for i in range(2):
                add_content(doc=document, align='Center', style_name='head_3')

            add_content(doc=document,
                        content="Перечень",
                        style_name='head_3',
                        align='Center')

            add_content(doc=document,
                        content='вопросов к программе №' + str(item_prog.index_programme) + ' ' + item_prog.name_programme,
                        style_name='head_3',
                        align='Center')

            add_content(doc=document, align='Center', style_name='head_3')

            table = document.add_table(rows=1, cols=2)
            select_type_inst = inst_mod.STDTypeInstWPD.query. \
                filter_by(type_instruction_wpd='Внешние').first()
            row_index = 0
            for item_theme in select_list_theme_prog:
                prev_row = row_num + 1
                num_theme += 1

                select_list_inst_prog = prog_mod.TimeInstructionInTheme.query. \
                    filter(prog_mod.TimeInstructionInTheme.id_theme_in_programme == item_theme.id). \
                    all()

                for item_inst in select_list_inst_prog:
                    index_instruction = inst_mod.InstructionWPD.query.get(item_inst.id_instruction)
                    select_question = inst_mod.QuestionInstruction.query.\
                        filter_by(id_instruction=index_instruction.id).\
                        all()
                    for item_question in select_question:
                        table.add_row()
                        row_index += 1
                        # print(row_index, item_question.question + ' ' + str(index_instruction.index_instruction))
                        add_content(doc=document,
                                    cell=table.cell(row_index-1, 0),
                                    content=str(row_index-1),
                                    column_width=1,
                                    style_name='text_1')
                        add_content(doc=document,
                                    align='left',
                                    cell=table.cell(row_index-1, 1),
                                    content=item_question.question + ' ' + str(index_instruction.index_instruction),
                                    column_width=10.8,
                                    style_name='text_1')

            for i in range(3):
                add_content(doc=document, align='Center', style_name='head_3')

            table = document.add_table(rows=1, cols=3)
            a = table.cell(0, 0)
            b = table.cell(0, 1)
            c = a.merge(b)
            add_content(doc=document,
                        cell=c,
                        content='ВОПРОСЫ РАЗРАБОТАНЫ:',
                        column_width=1.8,
                        style_name='text_11_bold',
                        align='left')
            row_num = 0
            if select_member_developer:
                for item_member in select_member_developer:
                    select_working = work_mod.Working.query.filter_by(id=item_member.id_member).all()
                    for item_working in select_working:
                        table.add_row()
                        row_num += 1
                        pos_working = work_mod.WorkingPosition.query.filter_by(id_working=item_working.id).first()
                        pos_select = div_mod.AllPosition.query.filter_by(id=pos_working.id_all_position).first()
                        pos_show = pos_select.position
                        div_select = div_mod.Division.query.filter_by(id=item_working.id_division).first()
                        if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
                            subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
                            subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
                            subj_select_show = subj_select.name_subject
                        else:
                            subj_select_show = ''

                        fill_commission(select_working=item_working, document=document, table=table, pos_show=pos_show,
                                        subj_select_show=subj_select_show, row_num=row_num)

            document.add_page_break()

            # list acquaintance programme learning.......................................................
            add_content(doc=document,
                        content='Лист ознакомления с перечнем вопросов к программе №' + str(item_prog.index_programme),
                        style_name='head_2')
            add_content(doc=document,
                        content=item_prog.name_programme,
                        style_name='head_2')

            add_content(doc=document, align='Center', style_name='head_2')

            list_acquaintance_table(document=document, item_prog=item_prog)

            document.add_page_break()


def fill_commission(select_working=None, document=None, table=None, pos_show=None, subj_select_show=None, row_num=0):
    add_content(doc=document,
                align='left',
                style_name='text_1',
                cell=table.cell(row_num, 0),
                content=pos_show,
                column_width=2)
    add_content(doc=document,
                align='left',
                style_name='text_1',
                cell=table.cell(row_num, 0),
                new_line=True,
                content=subj_select_show,
                par=1)
    add_content(doc=document,
                style_name='text_1',
                cell=table.cell(row_num, 1),
                content=' ',
                column_width=1.8)
    add_content(doc=document,
                style_name='text_1, underline',
                cell=table.cell(row_num, 1),
                new_line=True,
                content='(согласовано СЭД)',
                par=1)
    add_content(doc=document,
                style_name='superscript',
                cell=table.cell(row_num, 1),
                new_line=True,
                content='(подпись)',
                par=2)

    fio = select_working.fio.split()
    fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'

    add_content(doc=document,
                style_name='text_1',
                cell=table.cell(row_num, 2),
                content=' ',
                column_width=1.8)
    add_content(doc=document,
                style_name='underline_11',
                cell=table.cell(row_num, 2),
                new_line=True,
                content=fio_show,
                par=1)
    add_content(doc=document,
                style_name='superscript',
                cell=table.cell(row_num, 2),
                new_line=True,
                content='(ФИО)',
                par=2)


def list_acquaintance_table(document=None, item_prog=None):
    # create table list add_style..................................................
    table = document.add_table(rows=1, cols=5, style='Table Grid')
    row_num = 0
    add_content(doc=document,
                cell=table.cell(row_num, 0),
                content='№ п/п',
                column_width=1,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 1),
                content='ФИО',
                column_width=4,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 2),
                content='Профессия',
                column_width=4,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 3),
                content='Дата',
                column_width=2,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 4),
                content='Подпись',
                column_width=2,
                style_name='head_3')
    table.add_row()
    row_num += 1

    add_content(doc=document,
                cell=table.cell(row_num, 0),
                content='1',
                column_width=1,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 1),
                content='2',
                column_width=4,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 2),
                content='3',
                column_width=4,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 3),
                content='4',
                column_width=2,
                style_name='head_3')
    add_content(doc=document,
                cell=table.cell(row_num, 4),
                content='5',
                column_width=2,
                style_name='head_3')

    if prog_mod.ListPositionInProgramme.query.filter_by(id_programme_learning=item_prog.id).all():
        select_pos_in_programme = prog_mod.ListPositionInProgramme.query. \
            filter_by(id_programme_learning=item_prog.id).all()
        for item_pos_in_programme in select_pos_in_programme:
            div_pos = div_mod.DivPosition.query.filter_by(id=item_pos_in_programme.id_div_position).first()
            select_working = work_mod.Working.query. \
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_pos.id_position). \
                filter(and_(work_mod.Working.id == work_mod.WorkingPosition.id_working,
                            work_mod.Working.id_division == div_pos.id_division)).all()
            for item_working in select_working:
                pos_item = div_mod.AllPosition.query.filter_by(id=div_pos.id_position).first()
                table.add_row()
                row_num += 1
                add_content(doc=document,
                            cell=table.cell(row_num, 0),
                            content=str(row_num - 1),
                            column_width=1,
                            style_name='text_1')
                add_content(doc=document,
                            align='left',
                            cell=table.cell(row_num, 1),
                            content=item_working.fio,
                            column_width=4,
                            style_name='text_1')
                add_content(doc=document,
                            align='left',
                            cell=table.cell(row_num, 2),
                            content=pos_item.position,
                            column_width=4,
                            style_name='text_1')
                add_content(doc=document,
                            cell=table.cell(row_num, 3),
                            content='',
                            column_width=2,
                            style_name='head_3')
                add_content(doc=document,
                            cell=table.cell(row_num, 4),
                            content='',
                            column_width=2,
                            style_name='head_3')
        for clear_row in range(1, 5):
            table.add_row()
            row_num += 1
            add_content(doc=document,
                        cell=table.cell(row_num, 0),
                        content=str(row_num - 1),
                        column_width=1,
                        style_name='text_1')
            add_content(doc=document,
                        align='left',
                        cell=table.cell(row_num, 1),
                        content='',
                        column_width=4,
                        style_name='text_1')
            add_content(doc=document,
                        align='left',
                        cell=table.cell(row_num, 1),
                        new_line=True,
                        content='',
                        column_width=4,
                        style_name='text_1')
            add_content(doc=document,
                        cell=table.cell(row_num, 3),
                        content='',
                        column_width=2,
                        style_name='head_3')
            add_content(doc=document,
                        cell=table.cell(row_num, 4),
                        content='',
                        column_width=2,
                        style_name='head_3')


def create_head_body_programme(document=None, item_prog=None, item_type=None):
    table = document.add_table(rows=1, cols=2)
    select_role = prog_mod.STDRoleCommissionProgramme.query.filter_by(name_role='Согласовант').first()
    if prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first():
        select_member = prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first()

        if work_mod.Working.query.filter_by(id=select_member.id_member).first():
            select_working = work_mod.Working.query.filter_by(id=select_member.id_member).first()
            div_pos_select = work_mod.WorkingPosition.query.filter_by(id_working=select_working.id).first()
            pos_select = div_mod.AllPosition.query.filter_by(id=div_pos_select.id_all_position).first()
            pos_show = pos_select.position
            div_select = div_mod.Division.query.filter_by(id=select_working.id_division).first()
            if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
                subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
                subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
                subj_select_show = subj_select.name_subject
            else:
                subj_select_show = 'не назначен'
        else:
            pos_show = 'не назначен'
            subj_select_show = 'не назначен'
            select_working = None
    else:
        pos_show = 'не назначен'
        subj_select_show = 'не назначен'
        select_working = None

    fill_head(select_working=select_working, document=document, table=table, pos_show=pos_show,
              subj_select_show=subj_select_show, cell=0)

    select_role = prog_mod.STDRoleCommissionProgramme.query.filter_by(name_role='Утверждает').first()
    if prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first():
        select_member = prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == select_role.id)).first()

        if work_mod.Working.query.filter_by(id=select_member.id_member).first():
            select_working = work_mod.Working.query.filter_by(id=select_member.id_member).first()
            if work_mod.WorkingPosition.query.filter_by(id_working=select_working.id).first():
                pos_working = work_mod.WorkingPosition.query.filter_by(id_working=select_working.id).first()
                pos_select = div_mod.AllPosition.query.filter_by(id=pos_working.id_all_position).first()
                pos_show = pos_select.position
            else:
                pos_show = 'не назначен'
            div_select = div_mod.Division.query.filter_by(id=select_working.id_division).first()
            if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
                subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
                subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
                subj_select_show = subj_select.name_subject
            else:
                subj_select_show = 'не назначен'
        else:
            pos_show = 'не назначен'
            subj_select_show = 'не назначен'
            select_working = None
    else:
        pos_show = 'не назначен'
        subj_select_show = 'не назначен'
        select_working = None

    fill_head(select_working=select_working, document=document, table=table, pos_show=pos_show,
              subj_select_show=subj_select_show, cell=1, align='right', content='“УТВЕРЖДАЮ”')
    name_type_file = ''
    if item_type == 'Обучение':
        name_type_file = ' обучения '
    if item_type == 'Инструктаж':
        name_type_file = ' инструктажа '

    add_content(doc=document,
                content='Программа №' + str(item_prog.index_programme) + name_type_file,
                style_name='underline')
    add_content(doc=document,
                content='Б - безопасным методам и '
                        'приемам выполнения работ при воздействии вредных и (или) опасных производственных '
                        'факторов, источников опасности, идентифицированных в рамках специальной оценки '
                        'условий труда и оценки профессиональных рисков;\nВ - безопасным методам и приемам '
                        'выполнения работ повышенной опасности, к которым предъявляются дополнительные '
                        'требования в соответствии с нормативными правовыми актами, содержащими '
                        'государственные нормативные требования охраны труда;\nоказание первой помощи пострадавшим;'
                        '\nиспользованию и применению СИЗ\n',
                style_name='underline')
    add_content(doc=document,
                content='(наименование программы',
                style_name='superscript')
    select_position = prog_mod.ListPositionInProgramme.query.\
        filter(prog_mod.ListPositionInProgramme.id_programme_learning == item_prog.id).\
        first()
    select_div = div_mod.DivPosition.query.get(select_position.id_div_position)
    select_pos = div_mod.AllPosition.query.get(select_div.id_position)
    add_content(doc=document,
                content=select_pos.position,
                style_name='underline')
    add_content(doc=document,
                content='(наименование должности (профессии, специальности), участка, подразделения)',
                style_name='superscript')


def fill_head(select_working=None, document=None, table=None, pos_show=None, subj_select_show=None, cell=0,
              align='left', content='"СОГЛАСОВАНО"'):
    now = datetime.datetime.now()
    add_content(doc=document,
                align=align,
                style_name='head_3',
                cell=table.cell(0, cell),
                content=content,
                column_width=8)
    add_content(doc=document,
                align=align,
                style_name='head_3',
                cell=table.cell(0, cell),
                new_line=True,
                content=pos_show,
                column_width=8,
                par=1)
    add_content(doc=document,
                align=align,
                style_name='head_3',
                cell=table.cell(0, cell),
                new_line=True,
                content=subj_select_show,
                column_width=8,
                par=2)
    if select_working:
        fio = select_working.fio.split()
        fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
    else:
        fio_show = 'не назначен'
    add_content(doc=document,
                align=align,
                style_name='head_3',
                cell=table.cell(0, cell),
                new_line=True,
                content=' ',
                column_width=8,
                par=3)
    add_content(doc=document,
                align=align,
                style_name='head_3, underline',
                cell=table.cell(0, cell),
                new_line=True,
                content='(согласовано СЭД)_' + fio_show,
                column_width=8,
                par=4)
    add_content(doc=document,
                align=align,
                style_name='head_3',
                cell=table.cell(0, cell),
                new_line=True,
                content='«_____» ______________ ' + str(now.year) + ' г.',
                column_width=8,
                par=5)


def add_commission(document=None, item_prog=None):
    add_content(doc=document, align='Center', style_name='head_2')

    table = document.add_table(rows=1, cols=3)
    add_content(doc=document,
                align='left',
                style_name='text_11_bold',
                cell=table.cell(0, 0),
                content='ПРОГРАММА РАЗРАБОТАНА:',
                column_width=1.8)
    table.add_row()

    developer = prog_mod.STDRoleCommissionProgramme.query.filter_by(name_role='Разработчик').first()
    if prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == developer.id)).all():
        select_member_developer = prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == developer.id)).all()
    else:
        select_member_developer = None
    row_num = 0
    if select_member_developer:
        for item_member in select_member_developer:
            select_working = work_mod.Working.query.filter_by(id=item_member.id_member).all()
            for item_working in select_working:
                table.add_row()
                row_num += 1
                pos_working = work_mod.WorkingPosition.query.filter_by(id_working=item_working.id).first()
                pos_select = div_mod.AllPosition.query.filter_by(id=pos_working.id_all_position).first()
                pos_show = pos_select.position
                div_select = div_mod.Division.query.filter_by(id=item_working.id_division).first()
                if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
                    subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
                    subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
                    subj_select_show = subj_select.name_subject
                else:
                    subj_select_show = ''
                fill_commission(select_working=item_working, document=document, table=table, pos_show=pos_show,
                                subj_select_show=subj_select_show, row_num=row_num)
        table.add_row()
        row_num += 1
        table.add_row()
        row_num += 1
        add_content(doc=document,
                    align='left',
                    style_name='text_11_bold',
                    cell=table.cell(row_num, 0),
                    content='СОГЛАСОВАНО:',
                    column_width=1.8)

    additional_coordinator = prog_mod.STDRoleCommissionProgramme.query.filter_by(name_role='Доп. согласовант').first()
    if prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == additional_coordinator.id)).all():
        select_member = prog_mod.MemberCommissionProgramme.query. \
            filter(and_(prog_mod.MemberCommissionProgramme.id_programme_learning == item_prog.id,
                        prog_mod.MemberCommissionProgramme.id_role == additional_coordinator.id)).all()
    else:
        select_member = None
    if select_member:
        for item_member in select_member:
            select_working = work_mod.Working.query.filter_by(id=item_member.id_member).all()
            for item_working in select_working:
                table.add_row()
                row_num += 1
                pos_working = work_mod.WorkingPosition.query.filter_by(id_working=item_working.id).first()
                if pos_working is None:
                    pos_show = 'не назначен'
                else:
                    pos_select = div_mod.AllPosition.query.filter_by(id=pos_working.id_all_position).first()
                    pos_show = pos_select.position
                div_select = div_mod.Division.query.filter_by(id=item_working.id_division).first()
                if subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first():
                    subj_div_select = subj_mod.SubjectDiv.query.filter_by(id_division=div_select.id).first()
                    subj_select = subj_mod.Subject.query.filter_by(id=subj_div_select.id_subject).first()
                    subj_select_show = subj_select.name_subject
                else:
                    subj_select_show = ''

                fill_commission(select_working=item_working, document=document, table=table, pos_show=pos_show,
                                subj_select_show=subj_select_show, row_num=row_num)

    return select_member_developer
