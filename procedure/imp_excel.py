import pandas as pd
from collections import namedtuple
from datetime import datetime, timedelta
from sqlalchemy import and_
import openpyxl as oxl
from openpyxl.styles import Font, NamedStyle, Alignment, Border, Side
import difflib

from config import engine
from config import basedir
from app import db, logger, app
import models.division_models as div_mod
import models.working_models as work_mod
import models.in_ikar_models as ik_mod
import logic_models.working_logic as work_log
import models.group_siz_models as siz_mod
import models.neural_models as neural_mod
import models.instruction_models as inst_mod
import logic_models.instruction_logic as inst_log


progress_bar = 0


def clear_table_key_word():
    db.session.close()
    try:
        neural_mod.NeuralInputKeyWord.__table__.drop(engine, checkfirst=False)
    except:
        print('scuko_key_word_drop_table')
    db.create_all()


def clear_table_learn():
    db.session.close()
    try:
        neural_mod.NeuralLearn.__table__.drop(engine, checkfirst=False)
    except:
        print('scuko_NeuralLearn_drop_table')
    db.create_all()


def clear_table_siz():
    db.session.close()
    try:
        siz_mod.GroupSiz.__table__.drop(engine, checkfirst=False)
        siz_mod.SizInGroup.__table__.drop(engine, checkfirst=False)
        siz_mod.AllSiz.__table__.drop(engine, checkfirst=False)
    except:
        print('scuko')
    db.create_all()


def clear_table_ikar(list_tab_work):
    app.app_context().push()
    db.create_all()
    db.session.close()
    try:
        for item in list_tab_work:
            if item:
                tab = item
                ik_mod.InIkar.query.filter_by(personnel_number=tab).delete()
    except:
        print('scuko - clear_table_ikar')


def clear_table_work():
    db.session.close()
    try:
        work_mod.Working.__table__.drop(engine)
        work_mod.WorkingPosition.__table__.drop(engine)
        div_mod.DivPosition.__table__.drop(engine)
        div_mod.Division.__table__.drop(engine)
        div_mod.AllPosition.__table__.drop(engine)
    except:
        pass
    db.create_all()


def progress(rows, index):
    global progress_bar
    progress_bar = round(100 / rows * index)


def similarity(text_one, text_two):
    text_one_lower = text_one.lower()
    text_two_lower = text_two.lower()
    matcher = difflib.SequenceMatcher(None, text_one_lower, text_two_lower)
    return matcher.ratio()


def learn_neural(file, column_learn_input_name, column_learn_out_name, column_learn_OTT, act):
    column_learn_input_name = int(column_learn_input_name)
    column_learn_out_name = int(column_learn_out_name)
    column_learn_OTT = int(column_learn_OTT)
    list_learn = []
    in_xls = namedtuple('in_xls', 'learn_input_name learn_out_name learn_OTT id_siz_bd')
    if act == 'import':
        clear_table_learn()
    # else:
    #     select = neural_mod.NeuralLearn.query.all()
    #     for item in select:
    #         siz = siz_mod.AllSiz.query.filter_by(id=item.id_out_name_siz).first()
    #         learn = in_xls(item.input_name_siz, siz.siz_name, siz.ott, siz.id)
    #         list_learn.append(learn)

    xls = pd.ExcelFile(file)
    xl = pd.read_excel(xls, sheet_name=0)
    count = xl.shape
    rows = count[0]
    try:
        select_siz = siz_mod.AllSiz.query.all()
        for row in range(0, rows):
            progress(rows, row)
            read_in_xls_input_name = str(xl.iloc[row, column_learn_input_name])
            read_in_xls_out_name = str(xl.iloc[row, column_learn_out_name])
            read_in_xls_ott = str(xl.iloc[row, column_learn_OTT])
            for item_bd in select_siz:
                name_matcher = similarity(item_bd.siz_name, read_in_xls_out_name)
                ott_matcher = similarity(item_bd.ott, read_in_xls_ott)
                if 0.9 < name_matcher and 0.9 < ott_matcher:
                    learn = in_xls(read_in_xls_input_name, read_in_xls_out_name, read_in_xls_ott, item_bd.id)
                    list_learn.append(learn)

        for item in list_learn:
            learn = neural_mod.NeuralLearn(input_name_siz=item.learn_input_name,
                                           id_out_name_siz=item.id_siz_bd)
            db.session.add(learn)

        db.session.commit()


    except:
        print('error learn import')

    global progress_bar
    progress_bar = 100
    return False


def key_word(file, column_key_word, act):
    global progress_bar
    column_key_word = int(column_key_word)
    list_key_word = []
    if act == 'import':
        clear_table_key_word()
    else:
        select = neural_mod.NeuralInputKeyWord.query.all()
        for item in select:
            list_key_word.append(item.neural_key_word)
    xls = pd.ExcelFile(file)
    xl = pd.read_excel(xls, sheet_name=0)
    count = xl.shape
    rows = count[column_key_word]
    try:
        for row in range(1, rows):
            progress(rows, row)
            boo = False
            read_in_xls = str(xl.iloc[row, column_key_word])
            if read_in_xls:
                for item in list_key_word:
                    if item == read_in_xls:
                        boo = True
                        if act == 'add':
                            list_key_word.remove(item)
            if not boo:
                list_key_word.append(read_in_xls)
        num_lair = 0
        for item in list_key_word:
            key_word = neural_mod.NeuralInputKeyWord(neural_key_word=item,
                                                     this_neural_lair=num_lair)
            db.session.add(key_word)

        db.session.commit()
    except:
        print('error imp key word')
        progress_bar = 100

    progress_bar = 100
    return False


def imp_activity(file, inf_row_begin, inf_point, inf_date):
    inf_row_begin = int(inf_row_begin)
    inf_point = int(inf_point)
    inf_date = int(inf_date)
    in_xls = namedtuple('in_xls', 'inf_point inf_date')
    list_all = []
    list_performed = []
    list_this_week = []
    list_next_week = []
    list_working = []
    xls = pd.ExcelFile(file)
    xl = pd.read_excel(xls, sheet_name=0)
    count = xl.shape
    rows = count[0]
    current_date = datetime.now().date()
    for row in range(inf_row_begin, rows):
        boo = True
        read_date = None
        try:
            read_date = datetime.date(xl.iloc[row, inf_date])
        except:
            boo = False
        if boo:
            # print(datetime.date(xl.iloc[row, inf_date]), row)
            read_activity = in_xls(str(xl.iloc[row, inf_point]), read_date)
            list_all.append(read_activity)

            if read_activity.inf_date <= current_date:
                list_performed.append(read_activity)

            if current_date - timedelta(days=7) < read_activity.inf_date < current_date:
                list_this_week.append(read_activity)

            if current_date < read_activity.inf_date <= current_date + timedelta(days=7):
                list_next_week.append(read_activity)

            if current_date < read_activity.inf_date:
                list_working.append(read_activity)

    wb = oxl.Workbook()
    ws = wb.active
    ws.title = 'Мероприятия'
    xl_style = NamedStyle('MyStyle')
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

    ws.cell(1, 1).value = 'все пункты'
    ws.cell(1, 1).style = 'MyStyle'
    ws.cell(1, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.column_dimensions[chr(1 + 64)].width = float(15 * 4.05)

    ws.cell(1, 2).value = 'выполненные пункты'
    ws.cell(1, 2).style = 'MyStyle'
    ws.cell(1, 2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.column_dimensions[chr(2 + 64)].width = float(15 * 4.05)

    ws.cell(1, 3).value = 'выполнено за прошедшею неделю'
    ws.cell(1, 3).style = 'MyStyle'
    ws.cell(1, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.column_dimensions[chr(3 + 64)].width = float(15 * 4.05)

    ws.cell(1, 4).value = 'будет выполнено на следующей неделе'
    ws.cell(1, 4).style = 'MyStyle'
    ws.cell(1, 4).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.column_dimensions[chr(4 + 64)].width = float(15 * 4.05)

    ws.cell(1, 5).value = 'Пункты в работе'
    ws.cell(1, 5).style = 'MyStyle'
    ws.cell(1, 5).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.column_dimensions[chr(4 + 64)].width = float(15 * 4.05)

    num = 0
    sum_str = ''
    for item in list_all:
        sum_str = sum_str + item.inf_point + ','
        num += 1

    ws.cell(2, 1).value = str(num) + '-' + sum_str
    ws.cell(2, 1).style = 'MyStyle'
    ws.cell(2, 1).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

    num = 0
    sum_str = ''
    for item in list_performed:
        sum_str = sum_str + item.inf_point + ','
        num += 1

    ws.cell(2, 2).value = str(num) + '-' + sum_str
    ws.cell(2, 2).style = 'MyStyle'
    ws.cell(2, 2).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

    num = 0
    sum_str = ''
    for item in list_this_week:
        sum_str = sum_str + item.inf_point + ','
        num += 1

    ws.cell(2, 3).value = str(num) + '-' + sum_str
    ws.cell(2, 3).style = 'MyStyle'
    ws.cell(2, 3).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

    num = 0
    sum_str = ''
    for item in list_next_week:
        sum_str = sum_str + item.inf_point + ','
        num += 1

    ws.cell(2, 4).value = str(num) + '-' + sum_str
    ws.cell(2, 4).style = 'MyStyle'
    ws.cell(2, 4).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

    num = 0
    sum_str = ''
    for item in list_working:
        sum_str = sum_str + item.inf_point + ','
        num += 1

    ws.cell(2, 5).value = str(num) + '-' + sum_str
    ws.cell(2, 5).style = 'MyStyle'
    ws.cell(2, 5).alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)

    date_file = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    name_file_excel = 'Отчет_по_мероприятиям ' + str(date_file) + '.xlsx'
    href = basedir + '/download/' + name_file_excel
    wb.save(href)

    global progress_bar
    progress_bar = 100
    return False


def imp_tab_ikar(file, inf_tab, inf_fio):
    inf_tab = int(inf_tab)
    inf_fio = int(inf_fio)
    in_xls = namedtuple('in_xls', 'inf_tab inf_fio')
    list_in_xls = []
    xls = pd.ExcelFile(file)
    xl = pd.read_excel(xls, sheet_name=0)
    count = xl.shape
    rows = count[0]
    try:
        for row in range(0, rows):
            progress(rows, row)
            read_in_xls = in_xls(str(xl.iloc[row, inf_tab]),
                                 str(xl.iloc[row, inf_fio]))
            list_in_xls.append(read_in_xls)
        i = 0
        working = work_mod.Working.query.all()
        for item in working:
            for row in list_in_xls:
                if item.fio in row.inf_fio:
                    item.personnel_number = row.inf_tab
                    valid = work_log.ActionWorking.edit_working(item)
                    list_in_xls.remove(row)
                    break
            i += 1

    except:
        print('error imp tab ikar')

    global progress_bar
    progress_bar = 100
    return False


def imp_ikar(file, list_tab_work, ik_tab, ik_date, ik_count, ik_name):
    ik_tab = int(ik_tab)
    ik_date = int(ik_date)
    ik_count = int(ik_count)
    ik_name = int(ik_name)
    clear_table_ikar(list_tab_work)
    ik_rows = namedtuple('ik_file', 'ik_tab ik_date ik_quantity ik_name')
    ik_array_row = []
    xls = pd.ExcelFile(file)
    xl = pd.read_excel(xls, sheet_name=0)
    count = xl.shape
    rows = count[0]
    i = 0
    try:
        for row in range(0, rows):
            if i < rows:
                progress(rows, i)
            read_ik_rows = ik_rows(str(xl.iloc[row, ik_tab]),
                                   datetime.date(xl.iloc[row, ik_date]),
                                   int(xl.iloc[row, ik_count]),
                                   str(xl.iloc[row, ik_name]))

            ik_array_row.append(read_ik_rows)
            i += 1
        count = len(list_tab_work)
        i = 0
        for item in list_tab_work:
            if i < count:
                progress(count, i)
            if item:
                for ik_row in ik_array_row:
                    if item == ik_row.ik_tab:
                        in_ikar = ik_mod.InIkar(personnel_number=ik_row.ik_tab,
                                                siz_name_ikar=ik_row.ik_name,
                                                quantity_ikar=ik_row.ik_quantity,
                                                date_is_used_ikar=ik_row.ik_date)
                        db.session.add(in_ikar)
            i += 1

        db.session.commit()
    except:
        print('error xls')

    global progress_bar
    progress_bar = 100
    return False


def imp_siz(file):
    # clear table SizInGroup, AllSiz.......
    clear_table_siz()
    siz = namedtuple('siz',
                     'gender_siz orderGet paragraph siz_name ott price type quantity term season type_size sheet')
    df = pd.ExcelFile(file)
    list_sheet = df.sheet_names
    list_siz = []

    for sheet in list_sheet:
        xl = pd.read_excel(file, sheet_name=sheet)
        count = xl.shape
        rows = count[0]
        try:
            for row in range(3, rows):
                progress(rows, row)
                boo = False
                typeSize = None

                if 'зим' in str(xl.iloc[row, 8]) or 'утеп' in str(xl.iloc[row, 8]):
                    seasons = 'зима'
                elif 'лет' in str(xl.iloc[row, 8]):
                    seasons = 'лето'
                else:
                    seasons = 'всесезон'
                season = siz_mod.STDSeason.query.filter_by(season=seasons).first()
                id_season = season.id

                price = str(xl.iloc[row, 10]).replace(',', '.')
                price = price.replace('-', '0')

                if 'муж' in str(xl.iloc[row, 1]):
                    genders = 'муж'
                elif 'жен' in str(xl.iloc[row, 1]):
                    genders = 'жен'
                else:
                    genders = 'всем'
                gender = work_mod.STDGender.query.filter_by(gender=genders).first()
                id_gender = gender.id

                if 'ком' in str(xl.iloc[row, 11]):
                    types = 'комплект'
                elif 'пар' in str(xl.iloc[row, 11]):
                    types = 'пара'
                elif 'шт' in str(xl.iloc[row, 11]):
                    types = 'штук'
                else:
                    types = None
                if types:
                    type_as = siz_mod.STDType.query.filter_by(type=types).first()
                    id_type = type_as.id
                else:
                    id_type = None
                read_siz = siz(id_gender,  # gender
                               str(xl.iloc[row, 6]),  # orderGet
                               str(xl.iloc[row, 7]),  # paragraph
                               str(xl.iloc[row, 8]).strip(),  # sizName
                               str(xl.iloc[row, 9]).strip(),  # ott
                               round(float(price), 2),  # price
                               id_type,  # type
                               int(xl.iloc[row, 12]),  # quantity
                               int(xl.iloc[row, 13]),  # term
                               id_season,  # season
                               typeSize,  # typeSize
                               sheet)  # nameGroup
                for item in list_siz:
                    if item.siz_name == read_siz.siz_name and item.ott == read_siz.ott:
                        boo = True
                list_siz.append(read_siz)
                if not boo:
                    all_siz = siz_mod.AllSiz(id_gender_siz=read_siz.gender_siz,
                                             siz_name=read_siz.siz_name,
                                             ott=read_siz.ott,
                                             price=read_siz.price,
                                             id_type=read_siz.type,
                                             id_season=read_siz.season)
                    db.session.add(all_siz)
            db.session.commit()
        except:
            print('error01')

    previous_sheet = None
    previous_gender = None
    id_group = 0
    status = 'all'
    try:
        for item in list_siz:
            if item.sheet != previous_sheet:
                previous_sheet = item.sheet
                previous_gender = None
            if item.gender_siz != previous_gender:
                previous_gender = item.gender_siz
                group_siz = siz_mod.GroupSiz(id_gender=item.gender_siz,
                                             name_group_siz=item.sheet,
                                             access_status=status)
                db.session.add(group_siz)
                db.session.commit()
        for item in list_siz:
            group_siz = siz_mod.GroupSiz.query.filter_by(name_group_siz=item.sheet).all()
            for row in group_siz:
                if row.id_gender == item.gender_siz:
                    id_group = row.id
            siz = siz_mod.AllSiz.query.filter_by(siz_name=item.siz_name).all()
            for row in siz:
                if row.ott == item.ott:
                    id_siz = row.id
                    select_siz_in_group = siz_mod.SizInGroup.query.filter_by(id_group_siz=id_group,
                                                                             id_siz=id_siz).first()
                    if select_siz_in_group:
                        select_siz_in_group.quantity = select_siz_in_group.quantity + item.quantity
                        db.session.commit()

                    else:
                        siz_in_group = siz_mod.SizInGroup(id_group_siz=id_group,
                                                          order_get=item.orderGet,
                                                          paragraph=item.paragraph,
                                                          id_siz=id_siz,
                                                          quantity=item.quantity,
                                                          term=item.term)
                        db.session.add(siz_in_group)
        db.session.commit()
    except:
        print('error02')

    global progress_bar
    progress_bar = 100
    return False


def imp_list_instruction(file, column_name, column_index, column_date):
    df = pd.read_excel(file)
    count = df.shape
    rows = count[0]
    column_name = int(column_name)
    column_index = int(column_index)
    column_date = int(column_date)

    for index in range(0, rows):
        progress(rows, index)

        index_inst = df.iloc[index, column_index].strip()
        type_inst = index_inst[0: 4]
        num_inst = index_inst[5: 8]
        year_inst = index_inst[len(index_inst) - 4: len(index_inst)]
        name_inst = df.iloc[index, column_name].strip()

        date = df.iloc[index, column_date]
        if date:
            try:
                valid_date = datetime.strptime(str(date), '%m/%d/%Y')
            except ValueError:
                valid_date = False
        else:
            valid_date = False
        instruction = inst_mod.InstructionWPD.query. \
            filter(and_(inst_mod.InstructionWPD.index_instruction.like('%' + type_inst + '%'),
                        inst_mod.InstructionWPD.index_instruction.like('%' + num_inst + '%'))).first()

        if instruction:
            instruction.index_instruction = type_inst + ' – ' + str(num_inst) + '-' + str(year_inst)
            if valid_date:
                instruction.date_confirmation = valid_date
            else:
                instruction.date_confirmation = None
            valid = inst_log.ActionInstructionWPD.edit_instruction_wpd(instruction)
            if valid is False:
                logger.error(valid, instruction, type_inst + ' – ' + str(num_inst) + '-' + str(year_inst))

    global progress_bar
    progress_bar = 100
    return False


def imp_division(file, col_div, col_pos, col_fio, col_tabel):
    # clear table Division, AllPosition, DivPosWorking, Working
    clear_table_work()
    df = pd.read_excel(file)
    count = df.shape
    rows = count[0]
    col_div = int(col_div)
    col_pos = int(col_pos)
    col_fio = int(col_fio)
    col_tabel = int(col_tabel)

    status = 'all'
    item_div = []
    item_pos = []
    for index in range(0, rows):
        progress(rows, index)
        boo = False
        for item in item_div:
            if item == str(df.iloc[index, col_div]):
                boo = True
        if not boo:
            item_div.append(str(df.iloc[index, col_div]))
            division = div_mod.Division(division=str(df.iloc[index, col_div]), access_status=status)
            db.session.add(division)

        boo = False
        for item in item_pos:
            if item == str(df.iloc[index, col_pos]):
                boo = True
        if not boo:
            item_pos.append(str(df.iloc[index, col_pos]))
            all_position = div_mod.AllPosition(position=str(df.iloc[index, col_pos]))
            db.session.add(all_position)

    db.session.commit()

    item_div_pos = []
    for index in range(0, rows):
        progress(rows, index)
        current_div = div_mod.Division.query.filter_by(division=str(df.iloc[index, col_div])).first()
        current_pos = div_mod.AllPosition.query.filter_by(position=str(df.iloc[index, col_pos])).first()
        boo = False
        for item in item_div_pos:
            if item == str(current_div.id) + '-' + str(current_pos.id):
                boo = True
        if not boo:
            item_div_pos.append(str(current_div.id) + '-' + str(current_pos.id))
            div_pos_working = div_mod.DivPosWorking(id_division=current_div.id, id_position=current_pos.id)
            db.session.add(div_pos_working)

    db.session.commit()

    for index in range(0, rows):
        progress(rows, index)
        current_div = div_mod.Division.query.filter_by(division=str(df.iloc[index, col_div])).first()
        current_pos = div_mod.AllPosition.query.filter_by(position=str(df.iloc[index, col_pos])).first()
        div_pos_working = div_mod.DivPosWorking.query.filter_by(id_division=current_div.id,
                                                                id_position=current_pos.id).first()
        fio = str(df.iloc[index, col_fio])
        tabel = str(df.iloc[index, col_tabel])
        ending = fio[-2:]
        gender = ''
        if ending == 'ич':
            gender = 'муж'
        if ending == 'на':
            gender = 'жен'
        if gender != '':
            std_gender = work_mod.STDGender.query.filter_by(gender=gender).first()
            id_gender = std_gender.id
        else:
            id_gender = None
        working = work_mod.Working(fio=fio,
                                   personnel_number=tabel,
                                   id_gender_working=id_gender,
                                   id_division=div_pos_working.id)
        db.session.add(working)
    db.session.commit()
    global progress_bar
    progress_bar = 100
    return False
