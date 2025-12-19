from app import db
from flask_login import current_user
from sqlalchemy import or_, and_

import models.training_courses_models as train_mod
from procedure.validation import validation
import models.division_models as div_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log
import procedure.construct_drop as drop


class ActionKeyTrainingCourses(train_mod.KeyTrainingCourses):
    def get_head_name(self=train_mod.KeyTrainingCourses):
        return self.order, self.list_tab_name

    def get_data_list(self=train_mod.KeyTrainingCourses, id_master=None):
        data = []
        select_key_courses = self.query.filter(self.id_training_courses == id_master).all()
        count = self.query.count()
        for key_courses in select_key_courses:
            data.append({'id': key_courses.id,
                         'key_training_courses': key_courses.key_training_courses})
        return self.order, data, count

    def get_to_add(self=train_mod.KeyTrainingCourses):
        drop_field = []
        def_drop = []
        list_tab_name = [{'key_training_courses': 'Ключевое слово'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'key_training_courses': 'inputField'}]
        data = [{'id': -1, 'key_training_courses': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def add_input_key_word(self=train_mod.KeyTrainingCourses, id_master=None):
        item = []
        field = ({'name': 'key_training_courses', 'item': self.key_training_courses, 'type': 'string',
                  'min_len': 3, 'max_len': 128})
        item.append({'field': field})
        valid = validation(item)
        select = train_mod.KeyTrainingCourses.query. \
            filter(and_(train_mod.KeyTrainingCourses.key_training_courses == self.key_training_courses,
                        train_mod.KeyTrainingCourses.id_training_courses == id_master)).count()
        if select > 0 and self.key_training_courses != 'zero':
            valid.update({'key_training_courses': 'Ключевое слово уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=train_mod.KeyTrainingCourses, id_edit=None):
        drop_field = []
        def_drop = []
        select = self.query.filter_by(id=id_edit).first()
        list_tab_name = [{'key_training_courses': 'Ключевое слово'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'key_training_courses': 'inputField'}]
        data = [{'id': select.id, 'key_training_courses': select.key_training_courses}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_key_word(self=train_mod.KeyTrainingCourses):
        item = []
        field = ({'name': 'key_training_courses', 'item': self.key_training_courses,
                  'type': 'string', 'min_len': 3, 'max_len': 128})
        item.append({'field': field})
        valid = validation(item)
        select = train_mod.KeyTrainingCourses.query.filter_by(key_training_courses=self.key_training_courses).all()
        for item in select:
            if item.id != self.id:
                valid.update({'key_training_courses': 'Ключевое слово уже существует'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionTrainingCourses(train_mod.TrainingCourses):
    def get_head_name(self=train_mod.TrainingCourses):
        return self.order, self.list_tab_name

    def get_data_list(self=train_mod.TrainingCourses):
        data = []
        select_training_courses = self.query.all()
        count = self.query.count()
        for training_courses in select_training_courses:
            data.append({'id': training_courses.id,
                         'name_training_courses': training_courses.name_training_courses,
                         'period_training_courses': training_courses.period_training_courses,
                         'justification_courses': training_courses.justification_courses})
        return self.order, data, count

    def get_to_add(self=train_mod.TrainingCourses):
        drop_field = []
        def_drop = []
        # type of field: inputField, checkList, dropField, dateField, floatField, intField
        type_field = [{'name_training_courses': 'inputField',
                       'period_training_courses': 'intField',
                       'justification_courses': 'inputField'}]
        data = [{'id': -1,
                 'name_training_courses': '',
                 'period_training_courses': '',
                 'justification_courses': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=train_mod.TrainingCourses):
        item = []
        respon = []
        field = ({'name': 'name_training_courses', 'item': self.name_training_courses, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        field = ({'name': 'justification_courses', 'item': self.justification_courses, 'type': 'string', 'min_len': 0,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = train_mod.TrainingCourses.query.filter_by(name_training_courses=self.name_training_courses).count()
        if select > 0:
            valid.update({'name_training_courses': 'Такой курс уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_edit(self=train_mod.TrainingCourses, id_edit=None):
        drop_field = []
        def_drop = []
        select = self.query.filter_by(id=id_edit).first()
        # type of field: inputField, checkList, dropField, dateField, floatField, intField
        type_field = [{'name_training_courses': 'inputField',
                       'period_training_courses': 'intField',
                       'justification_courses': 'inputField'}]
        data = [{'id': select.id,
                 'name_training_courses': select.name_training_courses,
                 'period_training_courses': select.period_training_courses,
                 'justification_courses': select.justification_courses}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=train_mod.TrainingCourses):
        item = []
        field = ({'name': 'name_training_courses', 'item': self.name_training_courses, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        field = ({'name': 'justification_courses', 'item': self.justification_courses, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = train_mod.TrainingCourses.query.filter_by(name_training_courses=self.name_training_courses).count()
        if select > 1:
            valid.update({'name_training_courses': 'Такой курс уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionCoursesAllPosition(train_mod.CoursesAllPosition):
    def get_head_name(self=train_mod.CoursesAllPosition):
        return self.order, self.list_tab_name

    def get_data_list(self=train_mod.CoursesAllPosition, id_training_courses=None):
        data = []
        count = self.query.filter_by(id_training_courses=id_training_courses).count()
        select = self.query.filter_by(id_training_courses=id_training_courses).\
            limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            select_position = div_mod.AllPosition.query.filter_by(id=item.id_all_position).first()
            data.append({'id': item.id,
                         'id_all_position': select_position.position})
        return self.order, data, count

    def get_to_add(self=train_mod.CoursesAllPosition, id_master=None):
        data = []
        list_tab_name = []
        type_field = []
        def_drop = []
        check_list = []
        if id_master:
            list_tab_name = [{'id_all_position': 'Наименование должностей'}]
            # type of field: inputField, checkList, dropField, dateField
            type_field = [{'id_all_position': 'checkList'}]
            check_list = drop.generate_check_list('position_course', id_master)
            data.append({'id': -1, 'id_all_position': ''})
        return self.order, data, list_tab_name, type_field, check_list, def_drop

    def new_records(self=train_mod.CoursesAllPosition):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]

    def edit_record(self=train_mod.TrainingCourses):
        item = []
        field = ({'name': 'name_training_courses', 'item': self.name_training_courses, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = train_mod.TrainingCourses.query.filter_by(name_training_courses=self.name_training_courses).count()
        if select > 1:
            valid.update({'name_training_courses': 'Такой курс уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionDivision(div_mod.Division):
    def get_head_name(self=div_mod.Division):
        list_tab_name = [{'division': 'Служба'}]
        return self.order, list_tab_name

    def get_data_list(self=div_mod.Division):
        data = []
        select = self.query.order_by(self.division.asc()).\
            filter(or_(self.access_status == current_user.access_user,
                       self.access_status == 'all')).\
            limit(self.in_page).offset(self.page*self.in_page).all()
        count = self.query.order_by(self.division.asc()).\
            filter(or_(self.access_status == current_user.access_user,
                       self.access_status == 'all')).count()
        for item in select:
            data.append({'id': item.id,
                         'division': item.division})
        return self.order, data, count


class ActionWorkingCourses(train_mod.WorkingCourses):
    def get_head_name(self=train_mod.WorkingCourses):
        return self.order, self.list_tab_name

    def get_data_list(self=train_mod.WorkingCourses, id_master=None):
        data = []
        select_working_courses = self.query.\
            filter(self.id_working == id_master).\
            all()
        count = self.query.\
            filter(self.id_working == id_master).\
            count()
        for item in select_working_courses:
            select_courses = train_mod.TrainingCourses.query.get(item.id_training_courses)
            data.append({'id': item.id,
                         'name_in_excel_courses': item.name_in_excel_courses,
                         'id_training_courses': select_courses.name_training_courses,
                         'training_center': item.training_center,
                         'serial_documents': item.serial_documents,
                         'date_documents': item.date_documents.strftime("%d.%m.%Y") if item.date_documents is not None else 'None'})
        return self.order, data, count

    def refresh_courses(self=train_mod.WorkingCourses):
        select_working = work_mod.Working.query.\
            join(div_mod.Division).filter(or_(div_mod.Division.access_status == current_user.access_user,
                                              div_mod.Division.access_status == 'all')).\
            all()
        for item_working in select_working:
            all_position = work_log.ActionWorking.get_position_working(item_working)
            select_courses_working = train_mod.WorkingCourses.query.\
                filter(train_mod.WorkingCourses.id_working == item_working.id).\
                all()
            for item_pos in all_position:
                select_courses_position = train_mod.CoursesAllPosition.query.\
                    filter(train_mod.CoursesAllPosition.id_all_position == item_pos.id).all()

                add = False
                for item_courses in select_courses_position:
                    select_boo = train_mod.WorkingCourses.query.\
                        filter(and_(train_mod.WorkingCourses.id_working == item_working.id,
                                    train_mod.WorkingCourses.id_training_courses == item_courses.id_training_courses)).\
                        first()
                    if not select_boo:
                        table = train_mod.WorkingCourses(id_training_courses=item_courses.id_training_courses,
                                                         id_working=item_working.id)
                        db.session.add(table)
                        add = True
                if add:
                    db.session.commit()
                if select_courses_position:
                    for item_courses_working in select_courses_working:
                        boo = True
                        for item_courses in select_courses_position:
                            if item_courses_working.id_training_courses == item_courses.id_training_courses:
                                boo = False
                        if boo:
                            train_mod.WorkingCourses.query.filter_by(id=item_courses_working.id).delete(
                                synchronize_session='evaluate')
                            db.session.commit()


class ActionWorkingTraining(work_mod.Working):
    def get_head_name(self=work_mod.Working):
        list_tab_name = [{'fio': 'ФИО',
                          'id_position': 'Должность'}]
        return self.order, list_tab_name

    def get_data_list(self=work_mod.Working, id_master=None):
        data = []
        access = current_user.access_user
        select_working = work_mod.Working.query.\
            filter(work_mod.Working.id_division == id_master).\
            order_by(work_mod.Working.fio.asc()).limit(work_mod.Working.in_page).\
            offset(work_mod.Working.page * work_mod.Working.in_page).all()
        count = work_mod.Working.query.\
            filter(work_mod.Working.id_division == id_master).\
            count()
        for working in select_working:
            position = work_log.ActionWorking.get_position_working(working, type_position='Основная')
            if position:
                data.append({'id': working.id,
                             'fio': working.fio,
                             'id_position': position.position})
            else:
                data.append({'id': working.id,
                             'fio': working.fio,
                             'id_position': 'Не назначено'})
        return self.order, data, count
