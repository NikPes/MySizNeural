import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side, PatternFill, Color
from openpyxl.utils import get_column_letter
from flask_login import current_user
import datetime
import calendar
from sqlalchemy import or_, and_

from app import db
from config import basedir
import models.division_models as div_mod
import models.subject_models as subj_mod
import models.working_models as work_mod
import models.group_siz_models as siz_mod
import models.in_ikar_models as in_ikar_mod
import models.downloads_models as down_mod

progress_excel = 0

excel_pp = {'1.1.1.': ['ОПЗ-01', 'ОПЗ-11'],
            '1.1.2.': ['ПЭ-01', 'ПЭ-06_мод._1'],
            '1.1.3.': ['БРМ-05'],
            '1.1.4.': ['КВП-08_мод._1', 'КВП-02', 'КВП-14'],
            '1.1.5.': ['ЭТВ-28_мод._1', 'ЭТВ-12'],
            '1.1.7.': ['ГУ-06', 'ГУ-03'],
            '1.2.1.': ['ОПЗу-46', 'ОПЗу-14', 'ОПЗу-62 мод. 1'],
            '1.2.3.': ['БРМу-14'],
            '1.2.4.': ['КВПу-30 мод. 1', 'КВПу-02', 'КВПу-58'],
            '1.2.5.': ['ЭТВу-34 мод. 1', 'ЭТВу-14'],
            '1.2.8.': ['Жу-02', 'Жу-06'],
            '2.1.1.': ['НБ-01'],
            '2.1.2.': ['НБт-01'],
            '2.1.3.': ['Рп-01', 'Рп-02', 'Р-01', 'Р-02'],
            '2.2.1.': ['НБту-01'],
            '2.2.2.': ['НБу-01', 'НБу-02'],
            '3.1.2.': ['БЖ-01', 'БМ-01'],
            '3.1.3.': ['СМ-01', 'СЖ-01'],
            '3.1.5.': ['СтМ-02'],
            '3.1.6.': ['БРМ-05'],
            '3.2.2.': ['СуМ-05', 'СуЖ-05'],
            '3.2.4.': ['СутМ-05'],
            '3.2.5.': ['БРМу-14'],
            '4.': ['Жилет сигнальный', 'Плащ влагозащитный'],
            '5.': ['Сапоги резиновые'],
            '6.': ['Каска защитная  белая', 'Шапка трикотажная', 'Подшлемник', 'Каска защитная  термостойкая  белая',
                   'Каска защитная  оранжевая', 'Каска защитная  термостойкая с щитком оранжевая'],
            '7.': ['Очки защитные открытого типа', 'Щиток защитный лицевой', 'Подшлемник сварщика'],
            '10.': ['Перчатки с полимерным покрытием', 'Перчатки с полимерным покрытием, нефтеморозостойкие',
                    'Перчатки шерстяные (вкладыши)',
                    'Перчатки термостойкие для защиты от термических рисков электрической дуги',
                    'Перчатки трикотажные с точечным покрытием', 'Перчатки виброзащитные',
                    'Перчатки для защиты от повышенных температур', 'Перчатки резиновые']}


def progress(rows, index):
    global progress_excel
    progress_excel = round(100 / rows * index)


def export_procuring_siz():
    global excel_pp
    year_file = basedir + '/stencil/СИЗ/' + 'БРНУ_Форма отчета обеспеченности работников СИЗ.xlsx'
    wb = oxl.load_workbook(year_file)
    wb.guess_types = True
    ws = wb.active
    xl_style = NamedStyle('MyStyleXLS')
    xl_style.font = Font(name='Franklin Gothic Book',
                         size=11,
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

    # count_working = work_mod.Working.query. \
    #     join(siz_mod.AllSiz, siz_mod.AllSiz.ott == item_ott). \
    #     join(siz_mod.SizInGroup, siz_mod.SizInGroup.id_siz == siz_mod.AllSiz.id). \
    #     join(siz_mod.GroupSiz, siz_mod.GroupSiz.id == siz_mod.SizInGroup.id_group_siz). \
    #     join(div_mod.AllPosition, div_mod.AllPosition.id_group_siz == siz_mod.GroupSiz.id). \
    #     join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id). \
    #     filter(and_(work_mod.Working.id_division == item_div.id,
    #                 work_mod.

    count_div = div_mod.Division.query.\
        join(subj_mod.Subject, subj_mod.Subject.access_status == current_user.access_user).\
        join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).\
        filter(div_mod.Division.id == subj_mod.SubjectDiv.id_division).\
        count()
    select_div = div_mod.Division.query.\
        join(subj_mod.Subject, subj_mod.Subject.access_status == current_user.access_user).\
        join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).\
        filter(div_mod.Division.id == subj_mod.SubjectDiv.id_division).\
        all()

    current_date = datetime.datetime.now().date()

    for key_pp, value_ott in excel_pp.items():
        for row_xl in range(2, 100):
            if ws.cell(row_xl, 1).value == key_pp:
                num_div = 0
                for item_div in select_div:
                    ws.cell(3, 5 + num_div).value = item_div.division
                    ws.cell(3, 18 + num_div).value = item_div.division
                    ws.cell(3, 31 + num_div).value = item_div.division
                    ws.cell(3, 44 + num_div).value = item_div.division
                    sum_count_working = 0
                    sum_count_siz = 0
                    sum_count_siz_ikar = 0
                    for item_ott in value_ott:
                        select_gender = work_mod.STDGender.query.all()
                        for item_gender in select_gender:
                            select_working = work_mod.Working.query.\
                                filter(and_(work_mod.Working.id_division == item_div.id,
                                            work_mod.Working.id_gender_working == item_gender.id)).\
                                all()
                            for item_working in select_working:
                                select_position = div_mod.AllPosition.query.\
                                    join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == item_working.id).\
                                    filter(div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position).\
                                    all()
                                for item_pos in select_position:
                                    item_group = siz_mod.GroupSiz.query.\
                                        filter(siz_mod.GroupSiz.id == item_pos.id_group_siz).\
                                        first()

                                    if item_group:
                                        current_group = siz_mod.GroupSiz.query.\
                                            join(siz_mod.AllSiz, siz_mod.AllSiz.ott == item_ott).\
                                            join(siz_mod.SizInGroup, siz_mod.SizInGroup.id_siz == siz_mod.AllSiz.id).\
                                            filter(and_(siz_mod.GroupSiz.name_group_siz == item_group.name_group_siz,
                                                        siz_mod.GroupSiz.id_gender == item_gender.id,
                                                        siz_mod.GroupSiz.id == siz_mod.SizInGroup.id_group_siz)).\
                                            first()
                                        if current_group:
                                            sum_count_working += 1

                                            select_siz_in_group = siz_mod.SizInGroup.query.\
                                                join(siz_mod.AllSiz, siz_mod.AllSiz.ott == item_ott).\
                                                filter(and_(siz_mod.SizInGroup.id_siz == siz_mod.AllSiz.id,
                                                            siz_mod.SizInGroup.id_group_siz == current_group.id)).\
                                                all()
                                            for item_siz_in_group in select_siz_in_group:
                                                sum_count_siz += item_siz_in_group.quantity

                                                select_siz_ikar = in_ikar_mod.InIkar.query.\
                                                    filter(and_(in_ikar_mod.InIkar.id_all_siz == item_siz_in_group.id_siz,
                                                                in_ikar_mod.InIkar.personnel_number == item_working.personnel_number)).\
                                                    all()
                                                for item_siz_ikar in select_siz_ikar:
                                                    # siz_select = siz_mod.AllSiz.query.get(item_siz_in_group.id_siz)
                                                    date_siz = add_months(item_siz_ikar.date_is_used_ikar, item_siz_in_group.term)
                                                    # if item_div.division == 'Аналитическая лаборатория':
                                                    #     print(item_working.fio)
                                                    #     print(item_siz_in_group.term, siz_select.ott, item_siz_ikar.quantity_ikar)
                                                    #     print(item_siz_ikar.date_is_used_ikar, date_siz, current_date)
                                                    if current_date <= date_siz:
                                                        sum_count_siz_ikar += item_siz_ikar.quantity_ikar

                    ws.cell(row_xl, 5 + num_div).value = sum_count_working
                    ws.cell(row_xl, 5 + num_div).style = 'MyStyleXLS'
                    ws.cell(row_xl, 5 + num_div).alignment = Alignment(horizontal='center',
                                                                       vertical='center',
                                                                       wrap_text=True)

                    ws.cell(row_xl, 18 + num_div).value = sum_count_siz
                    ws.cell(row_xl, 18 + num_div).style = 'MyStyleXLS'
                    ws.cell(row_xl, 18 + num_div).alignment = Alignment(horizontal='center',
                                                                        vertical='center',
                                                                        wrap_text=True)

                    ws.cell(row_xl, 31 + num_div).value = sum_count_siz_ikar
                    ws.cell(row_xl, 31 + num_div).style = 'MyStyleXLS'
                    ws.cell(row_xl, 31 + num_div).alignment = Alignment(horizontal='center',
                                                                        vertical='center',
                                                                        wrap_text=True)
                    num_div += 1

    date_file_to_base = str(datetime.datetime.now().strftime("%m.%d.%Y %H:%M:%S"))
    date_file = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S").replace(":", "-")
    name_file_excel = 'Обеспеченность СИЗ 2022 ' + current_user.login_user + ' ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    link_file = down_mod.LinkDownloads(name_file=name_file_excel,
                                       href_file=href,
                                       date_create=date_file_to_base,
                                       description='Обеспеченность СИЗ',
                                       access_status=current_user.access_user)
    db.session.add(link_file)
    db.session.commit()

    global progress_excel
    progress_excel = 100


def add_months(source_date, months):
    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1
    day = min(source_date.day, calendar.monthrange(year, month)[1])
    return datetime.date(year, month, day)
