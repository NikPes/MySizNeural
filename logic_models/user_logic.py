from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import current_user
from app import db
from models.user_models import User, STDStatusUser

import procedure.construct_drop as drop
from procedure.validation import validation
import models.subject_models as subj_mod


class ActionUser(User):
    def get_count(self=User):
        select = self.query.all()
        return select.count

    def add_user(self):
        item = []
        respon = []
        field = ({'name': 'login_user', 'item': self.login_user, 'type': 'string', 'min_len': 4, 'max_len': 60})
        item.append({'field': field})
        field = ({'name': 'pass_user', 'item': self.pass_user, 'type': 'string', 'min_len': 4, 'max_len': 20})
        item.append({'field': field})
        field = ({'name': 'status_user', 'item': self.status_user, 'type': 'string', 'min_len': 4, 'max_len': 60})
        item.append({'field': field})
        field = ({'name': 'access_user', 'item': self.access_user, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = User.query.filter_by(login_user=self.login_user).count()
        if select > 0:
            valid.update({'login_user': 'Данный логин уже занят'})
            valid.update({'valid': False})
        if valid['valid']:
            self.hash_pass_user = generate_password_hash(self.pass_user)
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def check_password(self, password):
        return check_password_hash(self.hash_pass_user, password)

    def get_head_name(self=User):
        list_tab_name = [{'login_user': 'Логин',
                          'pass_user': 'Пароль',
                          'status_user': 'Статус',
                          'access_user': 'Доступ',
                          'id_subject': 'Объект'}]
        return self.order, list_tab_name

    def get_data_list(self=User):
        order = ['id', 'login_user', 'pass_user', 'status_user', 'access_user', 'id_subject']
        data = []
        if current_user.status_user == 'root' and current_user.access_user == 'all':
            select = self.query.limit(self.in_page).offset(self.page * self.in_page).all()
            for item in select:
                if subj_mod.Subject.query.get(item.id_subject):
                    select_subject = subj_mod.Subject.query.get(item.id_subject)
                    subject_show = select_subject.name_subject
                else:
                    subject_show = ''
                data.append({'id': item.id,
                             'login_user': item.login_user,
                             'pass_user': '******',
                             'status_user': item.status_user,
                             'access_user': item.access_user,
                             'id_subject': subject_show})
            count = self.query.count()
        else:
            select = self.query.filter_by(access_user=current_user.access_user).limit(self.in_page).\
                offset(self.page*self.in_page)
            for item in select:
                if subj_mod.Subject.query.get(item.id_subject):
                    select_subject = subj_mod.Subject.query.get(item.id_subject)
                    subject_show = select_subject.name_subject
                else:
                    subject_show = ''
                data.append({'id': item.id,
                             'login_user': item.login_user,
                             'pass_user': '******',
                             'status_user': item.status_user,
                             'access_user': item.access_user,
                             'id_subject': subject_show})
            count = self.query.filter_by(access_user=current_user.access_user).count()
        return data, order, count

    def get_to_edit(self=User, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        data = []
        list_tab_name = []
        type_field = []
        drop_field = []
        def_drop = []
        order = []
        if current_user.status_user == 'root':
            order = ['id', 'login_user', 'pass_user', 'status_user', 'access_user', 'id_subject']
            list_tab_name.append({'login_user': 'Логин'})
            list_tab_name.append({'pass_user': 'Пароль'})
            list_tab_name.append({'status_user': 'Права'})
            list_tab_name.append({'access_user': 'Доступ'})
            list_tab_name.append({'id_subject': 'Объект'})
            # type of field: inputField, checkField, dropField, dateField
            type_field.append({'login_user': 'inputField'})
            type_field.append({'pass_user': 'inputField'})
            type_field.append({'status_user': 'dropField'})
            type_field.append({'access_user': 'inputField'})
            type_field.append({'id_subject': 'dropField'})
            drop_field, def_drop = drop.generate_drop('STDStatusUser', select.id)
            if subj_mod.Subject.query.get(select.id_subject):
                select_subject = subj_mod.Subject.query.get(select.id_subject)
                subject_show = select_subject.name_subject
            else:
                subject_show = ''
            data.append({'id': select.id,
                         'login_user': select.login_user,
                         'pass_user': '******',
                         'status_user': select.status_user,
                         'access_user': select.access_user,
                         'id_subject': subject_show})
        elif current_user.status_user == 'admin':
            order = ['id', 'login_user', 'pass_user', 'status_user']
            list_tab_name.append({'login_user': 'Наименование'})
            list_tab_name.append({'pass_user': 'Пароль'})
            list_tab_name.append({'status_user': 'Права'})
            list_tab_name.append({'id_subject': 'Объект'})
            # type of field: inputField, checkField, dropField, dateField
            type_field.append({'login_user': 'inputField'})
            type_field.append({'pass_user': 'inputField'})
            type_field.append({'status_user': 'dropField'})
            type_field.append({'id_subject': 'dropField'})
            drop_field, def_drop, def_div, def_pos = drop.generate_drop('STDStatusUser', '-1')
            if subj_mod.Subject.query.get(select.id_subject):
                select_subject = subj_mod.Subject.query.get(select.id_subject)
                subject_show = select_subject.name_subject
            else:
                subject_show = ''
            data.append({'id': select.id,
                         'login_user': select.login_user,
                         'pass_user': '******',
                         'status_user': select.status_user,
                         'id_subject': subject_show})
        return order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_user(self=User):
        item = []
        respon = []
        field = ({'name': 'login_user', 'item': self.login_user, 'type': 'string', 'min_len': 4, 'max_len': 60})
        item.append({'field': field})
        if self.pass_user != '******':
            field = ({'name': 'pass_user', 'item': self.pass_user, 'type': 'string', 'min_len': 4, 'max_len': 20})
            item.append({'field': field})
        field = ({'name': 'status_user', 'item': self.status_user, 'type': 'string', 'min_len': 4, 'max_len': 60})
        item.append({'field': field})
        field = ({'name': 'access_user', 'item': self.access_user, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = User.query.filter_by(login_user=self.login_user).all()
        for item in select:
            if item.id != self.id:
                valid.update({'login_user': 'Логин занят'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            if self.pass_user != '******':
                self.hash_pass_user = generate_password_hash(self.pass_user)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_add(self=User):
        data = []
        list_tab_name = []
        type_field = []
        drop_field = []
        def_drop = []
        if current_user.status_user == 'root':
            order = ['id', 'login_user', 'pass_user', 'status_user', 'access_user']
            list_tab_name.append({'login_user': 'Логин'})
            list_tab_name.append({'pass_user': 'Пароль'})
            list_tab_name.append({'status_user': 'Права'})
            list_tab_name.append({'access_user': 'Доступ'})
            list_tab_name.append({'id_subject': 'Объект'})
            # type of field: inputField, checkList, dropField, dateField
            type_field.append({'login_user': 'inputField'})
            type_field.append({'pass_user': 'inputField'})
            type_field.append({'status_user': 'dropField'})
            type_field.append({'access_user': 'inputField'})
            type_field.append({'id_subject': 'dropField'})
            drop_field, def_drop = drop.generate_drop('STDStatusUser', -1)
            data.append({'id': -1,
                         'login_user': '',
                         'pass_user': '',
                         'status_user': '',
                         'access_user': ''})
            return order, data, list_tab_name, type_field, drop_field, def_drop
        elif current_user.status_user == 'admin':
            order = ['id', 'login_user', 'pass_user', 'status_user']
            list_tab_name.append({'login_user': 'Логин'})
            list_tab_name.append({'pass_user': 'Пароль'})
            list_tab_name.append({'status_user': 'Права'})
            list_tab_name.append({'id_subject': 'Объект'})
            # type of field: inputField, checkList, dropField, dateField
            type_field.append({'login_user': 'inputField'})
            type_field.append({'pass_user': 'inputField'})
            type_field.append({'status_user': 'dropField'})
            type_field.append({'id_subject': 'dropField'})
            drop_field, def_drop, def_div, def_pos = drop.generate_drop('STDStatusUser', '-1')
            data.append({'id': -1,
                         'login_user': '',
                         'pass_user': '',
                         'status_user': '',
                         'access_user': '',
                         'id_subject': ''})
            return order, data, list_tab_name, type_field, drop_field, def_drop
        else:
            return 'error'


class ActionSTDStatusUser(STDStatusUser):
    def add_stdstatus_user(self):
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        db.session.add(self)
        db.session.commit()
        return respon
