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


def export_admission_order(begin_number=None, end_number=None):
    pass


def validation_order():
    pass


def fill_head_order():
    pass


def fill_safety_order():
    pass


def fill_app_order():
    pass
