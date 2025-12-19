from app import db, app
import pandas as pd
from flask_login import current_user
from sqlalchemy import or_, and_
from datetime import datetime, timedelta

import models.working_models as work_mod
import logic_models.working_logic as work_log
import models.division_models as div_mod
import models.training_courses_models as train_mod

progress_bar = 0


def progress(rows, index):
    global progress_bar
    progress_bar = round(100 / rows * index)


def imp_courses(file, col_fio, col_prog, col_uc, col_number, col_dates, access):
    # clear table Division, AllPosition, DivPosWorking, Working
    app.app_context().push()
    xls = pd.ExcelFile(file)
    xl = pd.read_excel(xls, sheet_name=0)
    count = xl.shape
    rows = count[0]
    col_fio = int(col_fio)
    col_prog = int(col_prog)
    col_uc = int(col_uc)
    col_number = int(col_number)
    col_date = int(col_dates)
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
    for item_working in select_working:
        progress(working_count, in_progress)
        for index in range(0, rows):
            key_in_file = str(xl.iloc[index, col_prog])
            fio_in_file = str(xl.iloc[index, col_fio])
            date_in_file = datetime.date(xl.iloc[index, col_date])
            uc_file = str(xl.iloc[index, col_uc])
            number_file = str(xl.iloc[index, col_number])
            if fio_in_file == item_working.fio:
                all_position = work_log.ActionWorking.get_position_working(item_working)
                for item_pos in all_position:
                    select_courses_position = train_mod.CoursesAllPosition.query.\
                        filter(train_mod.CoursesAllPosition.id_all_position == item_pos.id).all()
                    for item_courses_pos in select_courses_position:
                        select_key_courses = train_mod.KeyTrainingCourses.query.\
                            filter(train_mod.KeyTrainingCourses.id_training_courses == item_courses_pos.id_training_courses).\
                            all()
                        for item_key in select_key_courses:
                            if fio_in_file == 'Адушев Дмитрий Викторович':
                                print(fio_in_file)
                                print(item_key.key_training_courses)
                            if item_key.key_training_courses in key_in_file:
                                if fio_in_file == 'Адушев Дмитрий Викторович':
                                    print(item_key.key_training_courses, key_in_file)
                                select_courses_working = train_mod.WorkingCourses.query.\
                                    filter(and_(train_mod.WorkingCourses.id_working == item_working.id,
                                                train_mod.WorkingCourses.id_training_courses == item_courses_pos.id_training_courses)).\
                                    first()
                                if select_courses_working:
                                    boo = False
                                    if select_courses_working.date_documents is None:
                                        boo = True
                                    else:
                                        if select_courses_working.date_documents <= date_in_file and boo is False:
                                            boo = True
                                    if boo:
                                        select_courses_working.name_in_excel_courses = str(key_in_file)
                                        select_courses_working.id_training_courses = item_courses_pos.id_training_courses
                                        select_courses_working.training_center = str(uc_file)
                                        select_courses_working.serial_documents = str(number_file)
                                        select_courses_working.date_documents = date_in_file
                                        db.session.add(select_courses_working)
        in_progress += 1
    db.session.commit()



    #
    # status = 'all'
    # item_div = []
    # item_pos = []
    # for index in range(0, rows):
    #     progress(rows, index)
    #     boo = False
    #     for item in item_div:
    #         if item == str(df.iloc[index, col_div]):
    #             boo = True
    #     if not boo:
    #         item_div.append(str(df.iloc[index, col_div]))
    #         division = div_mod.Division(division=str(df.iloc[index, col_div]), access_status=status)
    #         db.session.add(division)
    #
    #     boo = False
    #     for item in item_pos:
    #         if item == str(df.iloc[index, col_pos]):
    #             boo = True
    #     if not boo:
    #         item_pos.append(str(df.iloc[index, col_pos]))
    #         all_position = div_mod.AllPosition(position=str(df.iloc[index, col_pos]))
    #         db.session.add(all_position)
    #
    # db.session.commit()
    #
    # item_div_pos = []
    # for index in range(0, rows):
    #     progress(rows, index)
    #     current_div = div_mod.Division.query.filter_by(division=str(df.iloc[index, col_div])).first()
    #     current_pos = div_mod.AllPosition.query.filter_by(position=str(df.iloc[index, col_pos])).first()
    #     boo = False
    #     for item in item_div_pos:
    #         if item == str(current_div.id) + '-' + str(current_pos.id):
    #             boo = True
    #     if not boo:
    #         item_div_pos.append(str(current_div.id) + '-' + str(current_pos.id))
    #         div_pos_working = div_mod.DivPosWorking(id_division=current_div.id, id_position=current_pos.id)
    #         db.session.add(div_pos_working)
    #
    # db.session.commit()
    #
    # for index in range(0, rows):
    #     progress(rows, index)
    #     current_div = div_mod.Division.query.filter_by(division=str(df.iloc[index, col_div])).first()
    #     current_pos = div_mod.AllPosition.query.filter_by(position=str(df.iloc[index, col_pos])).first()
    #     div_pos_working = div_mod.DivPosWorking.query.filter_by(id_division=current_div.id,
    #                                                             id_position=current_pos.id).first()
    #     fio = str(df.iloc[index, col_fio])
    #     tabel = str(df.iloc[index, col_tabel])
    #     ending = fio[-2:]
    #     gender = ''
    #     if ending == 'ич':
    #         gender = 'муж'
    #     if ending == 'на':
    #         gender = 'жен'
    #     if gender != '':
    #         std_gender = work_mod.STDGender.query.filter_by(gender=gender).first()
    #         id_gender = std_gender.id
    #     else:
    #         id_gender = None
    #     working = work_mod.Working(fio=fio,
    #                                personnel_number=tabel,
    #                                id_gender_working=id_gender,
    #                                id_division=div_pos_working.id)
    #     db.session.add(working)
    # db.session.commit()
    global progress_bar
    progress_bar = 100
    return False