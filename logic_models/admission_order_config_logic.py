from app import db
import datetime
from flask_login import current_user
from sqlalchemy import and_

import models.admission_order_models as ad_order_mod
import models.manufacture_factory_models as fac_mod
import models.division_models as div_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionSTDAdmissionOrder(ad_order_mod.STDAdmissionOrder):
    def get_head_name(self=ad_order_mod.STDAdmissionOrder):
        return self.order, self.list_tab_name

    def get_data_list(self=ad_order_mod.STDAdmissionOrder):
        data = []
        count = self.query.count()
        select = self.query.order_by(ad_order_mod.STDAdmissionOrder.name_order.asc()).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            select_enumeration_workings = ad_order_mod.STDEnumerationWork.query.get(item.id_enumeration_workings)
            data.append({'id': item.id,
                         'name_order': item.name_order,
                         'id_enumeration_workings': select_enumeration_workings.name_work})
        return self.order, data, count

    def get_to_add(self=ad_order_mod.STDAdmissionOrder):
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'name_order': 'inputField',
                       'id_enumeration_workings': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='STDAdmissionOrder')
        data = [{'id': -1,
                 'name_order': '',
                 'id_enumeration_workings': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=ad_order_mod.STDAdmissionOrder):
        item = []
        send_data = []
        field = ({'name': 'name_order', 'item': self.name_order, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})

        valid = validation(item)
        select_tab = ad_order_mod.STDAdmissionOrder.query.\
            filter(ad_order_mod.STDAdmissionOrder.name_order == self.name_order).count()
        if 0 < select_tab:
            valid.update({'name_order': 'Наряд с таким наименованием уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data

    def get_to_edit(self=ad_order_mod.STDAdmissionOrder, id_edit=None):
        select = self.query.get(id_edit)
        data = []
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field = [{'name_order': 'inputField',
                       'id_enumeration_workings': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='STDAdmissionOrder')
        select_enumeration_workings = ad_order_mod.STDEnumerationWork.query.get(select.id_enumeration_workings)
        select_type_order = ad_order_mod.STDTypeOrder.query.get(select_enumeration_workings.id_type_order)
        data.append({'id': select.id,
                     'name_order': select.name_order,
                     'id_enumeration_workings': select_enumeration_workings.name_work +
                                                '(' + select_type_order.name_type_order + ')'})
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=ad_order_mod.STDAdmissionOrder):
        item = []
        respon = []
        field = ({'name': 'name_order', 'item': self.name_order, 'type': 'string', 'min_len': 4,
                  'max_len': 250})
        item.append({'field': field})
        valid = validation(item)
        select = ad_order_mod.STDAdmissionOrder.query.\
            filter(ad_order_mod.STDAdmissionOrder.name_order == self.name_order).count()
        if select > 1:
            valid.update({'name_order': 'Станжартный наряд с таким наименованием уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDEnumerationWork(ad_order_mod.STDEnumerationWork):
    def get_head_name(self=ad_order_mod.STDEnumerationWork):
        return self.order, self.list_tab_name

    def get_data_list(self=ad_order_mod.STDEnumerationWork):
        data = []
        count = self.query.count()
        select = self.query.order_by(ad_order_mod.STDEnumerationWork.name_work.asc()).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            select_type_order = ad_order_mod.STDTypeOrder.query.get(item.id_type_order)
            data.append({'id': item.id,
                         'name_work': item.name_work,
                         'id_type_order': select_type_order.name_type_order})
        return self.order, data, count

    def get_to_add(self=ad_order_mod.STDEnumerationWork):
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'name_work': 'inputField',
                       'id_type_order': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='STDEnumerationWork')
        data = [{'id': -1,
                 'name_work': '',
                 'id_type_order': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=ad_order_mod.STDEnumerationWork):
        item = []
        send_data = []
        field = ({'name': 'name_work', 'item': self.name_work, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})

        valid = validation(item)
        select_tab = ad_order_mod.STDEnumerationWork.query.\
            filter(ad_order_mod.STDEnumerationWork.name_work == self.name_work).count()
        if 0 < select_tab:
            valid.update({'name_work': 'Вид работ с таким наименованием уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data

    def get_to_edit(self=ad_order_mod.STDEnumerationWork, id_edit=None):
        select = self.query.get(id_edit)
        data = []
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field = [{'name_work': 'inputField',
                       'id_type_order': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='STDEnumerationWork')
        select_type_order = ad_order_mod.STDTypeOrder.query.get(select.id_type_order)
        data.append({'id': select.id,
                     'name_work': select.name_work,
                     'id_type_order': select_type_order.name_type_order})
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=ad_order_mod.STDEnumerationWork):
        item = []
        respon = []
        field = ({'name': 'name_work', 'item': self.name_work, 'type': 'string', 'min_len': 4,
                  'max_len': 250})
        item.append({'field': field})
        valid = validation(item)
        select = ad_order_mod.STDEnumerationWork.query.\
            filter(ad_order_mod.STDEnumerationWork.name_work == self.name_work).count()
        if select > 1:
            valid.update({'name_work': 'Базовый наряд с таким наименованием уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionMemberCommissionOrder(ad_order_mod.MemberCommissionOrder):
    def get_head_name(self=ad_order_mod.MemberCommissionOrder):
        order = ['id',
                 'id_member',
                 'id_role',
                 'access_status']
        return order, self.list_tab_name

    def get_data_list(self=ad_order_mod.MemberCommissionOrder, id_master=None):
        data = []
        count = 0
        if id_master:
            count = self.query.filter(and_(self.access_status == current_user.access_user,
                                           self.id_enumeration_work == id_master)).count()
            select = self.query.order_by(ad_order_mod.MemberCommissionOrder.id_role.asc()). \
                filter(and_(self.access_status == current_user.access_user,
                            self.id_enumeration_work == id_master)).\
                limit(self.in_page).\
                offset(self.page * self.in_page).\
                all()
            for item in select:
                if work_mod.Working.query.get(item.id_member):
                    member = work_mod.Working.query.get(item.id_member)
                    position = work_log.ActionWorking.get_position_working(member, 'Основная')
                    member_show = member.fio + ' (' + position.position + ')'
                else:
                    member_show = 'Удален'
                if ad_order_mod.STDRoleCommissionOrder.query.filter_by(id=item.id_role).first():
                    role = ad_order_mod.STDRoleCommissionOrder.query.filter_by(id=item.id_role).first()
                    show_role = role.std_role
                else:
                    show_role = 'Не назначен'
                data.append({'id': item.id,
                             'id_member': member_show,
                             'id_role': show_role})
        return self.order, data, count

    def get_to_add(self=ad_order_mod.MemberCommissionOrder, id_master=-1):
        order = ['id', 'id_member']
        def_drop = []
        list_tab_name = [{'id_member': 'ФИО'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_member': 'checkList'}]
        check_list = drop.generate_check_list('MemberCommissionOrder', id_master)
        data = [{'id': -1,
                 'id_member': ''}]
        return order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=ad_order_mod.MemberCommissionOrder):
        item = []
        send_respond = []
        valid = {}
        valid.update({'valid': True})
        send_respond.append({'valid': valid})
        if valid['valid'] is True:
            db.session.commit()
        send_respond.append({'valid': valid})
        return send_respond

    def get_to_edit(self=ad_order_mod.MemberCommissionOrder, id_edit=None):
        select = self.query.get(id_edit)
        order = ['id', 'id_role']
        list_tab_name = [{'id_role': 'Роль работника'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'id_role': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('STDRoleCommissionOrder')
        if ad_order_mod.STDRoleCommissionOrder.query.filter_by(id=select.id_role).first():
            role_show = ad_order_mod.STDRoleCommissionOrder.query.filter_by(id=select.id_role).first()
            role_show = role_show.std_role
        else:
            role_show = None
        data = [{'id': select.id,
                 'id_role': role_show}]
        return order, data, list_tab_name, type_field, drop_field, def_drop
