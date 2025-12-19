from app import db
from flask_login import current_user
from sqlalchemy import or_

# from models.division_models import Division, AllPosition, DivPosWorking

import models.division_models as div_mod
import models.subject_models as subj_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionSubject(subj_mod.Subject):
    def get_head_name(self=subj_mod.Subject):
        if current_user.status_user == 'root':
            list_tab_name = [{'name_subject': 'Объект',
                              'name_city': 'Город/поселение',
                              'access_status': 'Доступ'}]
        else:
            list_tab_name = [{'name_subject': 'Объект',
                              'name_city': 'Город/поселение'}]
        return self.order, list_tab_name

    def get_data_list(self=subj_mod.Subject):
        data = []
        if current_user.status_user == 'root':
            select = self.query.\
                order_by(self.name_subject.asc()).limit(self.in_page).offset(self.page * self.in_page).all()
            count = self.query.count()
            for item in select:
                data.append({'id': item.id,
                             'name_subject': item.name_subject,
                             'name_city': item.name_city,
                             'access_status': item.access_status})
        else:
            select = self.query.\
                order_by(self.name_subject.asc()).filter(or_(self.access_status == current_user.access_user,
                                                             self.access_status == 'all')).\
                limit(self.in_page).offset(self.page*self.in_page)
            count = self.query.filter_by(access_status=current_user.access_user).count()
            for item in select:
                data.append({'id': item.id,
                             'name_subject': item.name_subject,
                             'name_city': item.name_city})
        return self.order, data, count

    def get_to_add(self=subj_mod.Subject):
        drop_field = []
        def_drop = []
        if current_user.status_user == 'root':
            list_tab_name = [{'name_subject': 'Объект',
                              'name_city': 'Город/поселение',
                              'access_status': 'Доступ'}]
            # type of field: inputField, checkList, dropField
            type_field = [{'name_subject': 'inputField',
                           'name_city': 'inputField',
                           'access_status': 'inputField'}]
            data = [{'id': -1,
                     'name_subject': '',
                     'name_city': '',
                     'access_status': ''}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        elif current_user.status_user == 'admin':
            list_tab_name = [{'name_subject': 'Объект',
                              'name_city': 'Город/поселение'}]
            # type of field: inputField, checkList, dropField
            type_field = [{'name_subject': 'inputField',
                           'name_city': 'inputField'}]
            data = [{'id': -1,
                     'name_subject': '',
                     'name_city': ''}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        else:
            return 'error'

    def add_subject(self=subj_mod.Subject):
        item = []
        field = ({'name': 'name_subject', 'item': self.name_subject, 'type': 'string', 'min_len': 4, 'max_len': 150})
        item.append({'field': field})
        field = ({'name': 'name_city', 'item': self.name_city, 'type': 'string', 'min_len': 4, 'max_len': 150})
        item.append({'field': field})
        field = ({'name': 'access_status', 'item': self.access_status, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = subj_mod.Subject.query.filter_by(name_subject=self.name_subject).count()
        if 0 < select:
            valid.update({'name_subject': 'Объект с таким именем уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=subj_mod.Subject, id_edit=None):
        drop_field = []
        def_drop = []
        select = self.query.filter_by(id=id_edit).first()
        if current_user.status_user == 'root':
            list_tab_name = [{'name_subject': 'Объект',
                              'name_city': 'Город/поселение',
                              'access_status': 'Доступ'}]
            # type of field: inputField, checkList, dropField, dateField, floatField
            type_field = [{'name_subject': 'inputField',
                           'name_city': 'inputField',
                           'access_status': 'inputField'}]
            data = [{'id': select.id,
                     'name_subject': select.name_subject,
                     'name_city': select.name_city,
                     'access_status': select.access_status}]
        else:
            list_tab_name = [{'name_subject': 'Объект',
                              'name_city': 'Город/поселение'}]
            # type of field: inputField, checkList, dropField, dateField, floatField
            type_field = [{'name_subject': 'inputField',
                           'name_city': 'inputField'}]
            data = [{'id': select.id,
                     'name_subject': select.name_subject,
                     'name_city': select.name_city}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=subj_mod.Subject):
        item = []
        field = ({'name': 'name_subject', 'item': self.name_subject, 'type': 'string', 'min_len': 1,
                  'max_len': 150})
        item.append({'field': field})
        field = ({'name': 'name_city', 'item': self.name_city, 'type': 'string', 'min_len': 1,
                  'max_len': 150})
        item.append({'field': field})
        valid = validation(item)
        select = subj_mod.Subject.query.\
            filter_by(name_subject=self.name_subject).count()
        if select > 1:
            valid.update({'name_subject': 'Объект с таким наименованием уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionSubjectDiv(subj_mod.SubjectDiv):
    def get_head_name(self=subj_mod.SubjectDiv):
        list_tab_name = [{'id_division': 'Службы объекта'}]
        return self.order, list_tab_name

    def get_data_list(self=subj_mod.SubjectDiv, id_subj=None):
        data = []
        count = self.query.filter_by(id_subject=id_subj).count()
        select = self.query.filter_by(id_subject=id_subj).limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            select_division = div_mod.Division.query.filter_by(id=item.id_division).first()
            data.append({'id': item.id, 'id_division': select_division.division})
        return self.order, data, count

    def get_to_add(self=subj_mod.SubjectDiv, id_master=None):
        data = []
        list_tab_name = []
        type_field = []
        def_drop = []
        check_list = []
        if id_master:
            list_tab_name = [{'id_division': 'Наименование служб'}]
            # type of field: inputField, checkList, dropField, dateField
            type_field = [{'id_division': 'checkList'}]
            check_list = drop.generate_check_list('div_subject', id_master)
            data.append({'id': -1, 'id_division': ''})
        return self.order, data, list_tab_name, type_field, check_list, def_drop

    def add_subj_div(self=subj_mod.SubjectDiv):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]
