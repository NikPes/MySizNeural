import math
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, NamedStyle, Border, Side, PatternFill, Color


def auto_height(ws=None):
    if ws is None:
        return False
    col_width = []
    max_height = 50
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
            if new_height < max_height:
                ws.row_dimensions[i + 1].height = new_height
            else:
                ws.row_dimensions[i + 1].height = max_height

    return ws


def add_style(wb=None):
    xl_style = NamedStyle('MyStyleNoBorder')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=11,
                         bold=True,
                         italic=False,
                         # vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    wb.add_named_style(xl_style)
    xl_style = NamedStyle('MyTitleNoBorder')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=12,
                         bold=True,
                         italic=False,
                         vertAlign=None,
                         underline='none',
                         strike=False,
                         color='FF000000')
    wb.add_named_style(xl_style)
    xl_style = NamedStyle('MyTitle')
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
    xl_style = NamedStyle('MyStyle')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=11,
                         bold=False,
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
    return fill_title
