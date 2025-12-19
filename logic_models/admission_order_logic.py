from app import db
import datetime
from flask_login import current_user

import models.admission_order_models as ad_order_mod
import models.manufacture_factory_models as fac_mod
import models.division_models as div_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionAdmissionOrder(ad_order_mod.AdmissionOrder):
    def get_head_name(self=ad_order_mod.AdmissionOrder):
        return self.order, self.list_tab_name

    def get_data_list(self=ad_order_mod.AdmissionOrder):
        data = []
        count = self.query.filter_by(access_status=current_user.access_user).count()
        select = self.query.order_by(ad_order_mod.AdmissionOrder.number_order.asc()).\
            filter_by(access_status=current_user.access_user).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            if item.begin_order:
                begin_order = datetime.datetime.strptime(str(item.begin_order), '%Y-%m-%d').date()
                begin_order_to_show = begin_order.strftime("%d.%m.%Y")
            else:
                begin_order_to_show = item.begin_order
            if item.end_order:
                end_order = datetime.datetime.strptime(str(item.end_order), '%Y-%m-%d').date()
                end_order_to_show = end_order.strftime("%d.%m.%Y")
            else:
                end_order_to_show = item.end_order
            data.append({'id': item.id,
                         'number_order': item.number_order,
                         'name_order': item.name_order,
                         'begin_order': begin_order_to_show,
                         'end_order': end_order_to_show})
        return self.order, data, count

    def get_to_add(self=ad_order_mod.AdmissionOrder):
        order = ['id', 'std_admission_order_name', 'number_order', 'name_order', 'id_list_worker_order', 'begin_order',
                 'end_order', 'storage', 'access_status']
        list_tab_name = [{'std_admission_order_name': 'Наименование стандартного наряда',
                          'number_order': 'Номер',
                          'name_order': 'Наименование работ',
                          'id_list_worker_order': 'Группа работников',
                          'begin_order': 'Начало',
                          'end_order': 'Окончание',
                          'storage': 'Сдан',
                          'access_status': 'Доступ'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'std_admission_order_name': 'dropField',
                       'number_order': 'intField',
                       'name_order': 'inputField',
                       'begin_order': 'dateField',
                       'end_order': 'dateField'}]
        drop_field, def_drop = drop.generate_drop(table_name='AdmissionOrderAdd')
        data = [{'id': -1,
                 'std_admission_order_name': '',
                 'number_order': '',
                 'name_order': '',
                 'begin_order': '',
                 'end_order': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop


class ActionFactoryInOrder(fac_mod.FactoryInOrder):
    def get_head_name(self=fac_mod.FactoryInOrder):
        return self.order, self.list_tab_name


class ActionMeasuresInFactory(fac_mod.MeasuresInFactory):
    def get_head_name(self=fac_mod.MeasuresInFactory):
        order = ['id', 'note_measures']
        return order, self.list_tab_name


class ActionSTDAttachmentsOrder(ad_order_mod.STDAttachmentsOrder):
    def new_records(self=ad_order_mod.STDAttachmentsOrder):
        item = []
        field = ({'name': 'note_attachments', 'item': self.note_attachments, 'type': 'string', 'min_len': 3,
                  'max_len': 128})
        item.append({'field': field})
        field = ({'name': 'name_attachments', 'item': self.name_attachments, 'type': 'string', 'min_len': 3,
                  'max_len': 64})
        item.append({'field': field})
        valid = validation(item)
        select = ad_order_mod.STDAttachmentsOrder.query.filter_by(note_attachments=self.note_attachments).count()
        if select > 0:
            valid.update({'note_attachments': 'Приложение для наряда уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDTypeAttachments(ad_order_mod.STDTypeAttachments):
    def new_records(self=ad_order_mod.STDTypeAttachments):
        item = []
        field = ({'name': 'type_attachments', 'item': self.type_attachments, 'type': 'string', 'min_len': 3,
                  'max_len': 128})
        item.append({'field': field})
        valid = validation(item)
        select = ad_order_mod.STDTypeAttachments.query.filter_by(type_attachments=self.type_attachments).count()
        if select > 0:
            valid.update({'type_attachments': 'Стандартный тип для приложения наряда уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDTypeOrder(ad_order_mod.STDTypeOrder):
    def new_records(self=ad_order_mod.STDTypeOrder):
        item = []
        field = ({'name': 'name_type_order', 'item': self.name_type_order, 'type': 'string', 'min_len': 3,
                  'max_len': 64})
        item.append({'field': field})
        valid = validation(item)
        select = ad_order_mod.STDTypeOrder.query.filter_by(name_type_order=self.name_type_order).count()
        if select > 0:
            valid.update({'name_type_order': 'Тип наряда уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDRoleCommissionOrder(ad_order_mod.STDRoleCommissionOrder):
    def new_records(self=ad_order_mod.STDRoleCommissionOrder):
        item = []
        respon = []
        field = ({'name': 'std_role', 'item': self.std_role, 'type': 'string', 'min_len': 3, 'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = ad_order_mod.STDRoleCommissionOrder.query.filter_by(std_role=self.std_role).count()
        if select > 0:
            valid.update({'item': 'Роль уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
