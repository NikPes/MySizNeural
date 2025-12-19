from app import db
from flask_login import current_user
from sqlalchemy import or_, and_
import datetime

from models.working_models import STDGender
import models.group_siz_models as siz_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionGroupSiz(siz_mod.GroupSiz):
    def get_name_group_siz(self=siz_mod.GroupSiz, id_item=None):
        name_group_siz = ''
        if id_item:
            group_siz = self.query.filter_by(id=id_item).first()
            if group_siz:
                name_group_siz = work_log.ActionSTDGender.get_gender(id_item=group_siz.id_gender) + ' - '\
                                 + group_siz.name_group_siz

        return name_group_siz

    def get_to_edit(self=siz_mod.GroupSiz, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        order = ['id', 'id_gender', 'name_group_siz', 'access_status']
        data = []
        list_tab_name = []
        type_field = []
        drop_field = []
        def_drop = []
        drop_field, def_drop = drop.generate_drop(table_name='GroupSiz', id_edit=id_edit)
        if work_mod.STDGender.query.filter_by(id=select.id_gender).first():
            select_gender = work_mod.STDGender.query.filter_by(id=select.id_gender).first()
            gender = select_gender.gender
        else:
            gender = 'None'
        if current_user.status_user == 'root':
            list_tab_name.append({'id_gender': 'Пол'})
            list_tab_name.append({'name_group_siz': 'Наименование группы'})
            list_tab_name.append({'access_status': 'Доступ'})
            # type of field: inputField, checkList, dropField
            type_field.append({'id_gender': 'dropField'})
            type_field.append({'name_group_siz': 'inputField'})
            type_field.append({'access_status': 'inputField'})
            data.append({'id': select.id,
                         'id_gender': gender,
                         'name_group_siz': select.name_group_siz,
                         'access_status': select.access_status})
        else:
            list_tab_name.append({'id_gender': 'Пол'})
            list_tab_name.append({'name_group_siz': 'Наименование группы'})
            type_field.append({'id_gender': 'dropField'})
            type_field.append({'name_group_siz': 'inputField'})
            data.append({'id': select.id, 'id_gender': gender, 'name_group_siz': select.name_group_siz})

        return order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_group_siz(self=siz_mod.GroupSiz):
        item = []
        respon = []
        field = ({'name': 'name_group_siz', 'item': self.name_group_siz, 'type': 'string', 'min_len': 4, 'max_len': 128})
        item.append({'field': field})
        field = ({'name': 'access_status', 'item': self.access_status, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = siz_mod.GroupSiz.query.\
            filter(and_(siz_mod.GroupSiz.name_group_siz == self.name_group_siz,
                        siz_mod.GroupSiz.id_gender == self.id_gender)).all()
        for item in select:
            if item.id != self.id:
                valid.update({'name_group_siz': 'Группа с таким наименованием и полом уже существует'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_add(self=siz_mod.GroupSiz):
        data = []
        list_tab_name = []
        type_field = []
        drop_field = []
        def_drop = []
        if current_user.status_user == 'root':
            order = ['id', 'id_gender', 'name_group_siz', 'access_status']
            list_tab_name.append({'id_gender': 'Пол'})
            list_tab_name.append({'name_group_siz': 'Наименование группы'})
            list_tab_name.append({'access_status': 'Доступ'})
            # type of field: inputField, checkList, dropField
            type_field.append({'id_gender': 'dropField'})
            type_field.append({'name_group_siz': 'inputField'})
            type_field.append({'access_status': 'inputField'})
            drop_field, def_drop = drop.generate_drop('STDGender', None)
            data.append({'id': -1, 'id_gender': '', 'name_group_siz': '', 'access_status': ''})
            return order, data, list_tab_name, type_field, drop_field, def_drop
        elif current_user.status_user == 'admin':
            order = ['id', 'id_gender', 'name_group_siz']
            list_tab_name.append({'id_gender': 'Пол'})
            list_tab_name.append({'name_group_siz': 'Наименование группы'})
            # type of field: inputField, checkList, dropField
            type_field.append({'id_gender': 'dropField'})
            type_field.append({'name_group_siz': 'inputField'})
            drop_field, def_drop = drop.generate_drop('STDGender', None)
            data.append({'id': -1, 'id_gender': '', 'name_group_siz': ''})
            return order, data, list_tab_name, type_field, drop_field, def_drop
        else:
            return 'error'

    def add_group_siz(self=siz_mod.GroupSiz):
        item = []
        respon = []
        field = ({'name': 'name_group_siz', 'item': self.name_group_siz, 'type': 'string', 'min_len': 4, 'max_len': 128})
        item.append({'field': field})
        valid = validation(item)
        select = siz_mod.GroupSiz.query.filter(siz_mod.GroupSiz.name_group_siz == self.name_group_siz,
                                               siz_mod.GroupSiz.id_gender == self.id_gender).count()
        if select > 0:
            valid.update({'nameGroupSIZ': 'Группа с таким наименованием и полом уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_head_name(self=siz_mod.GroupSiz):
        if current_user.status_user == 'root':
            list_tab_name = [{'id_gender': 'Пол',
                              'name_group_siz': 'Наименование группы',
                              'access_status': 'Доступ'}]
        else:
            list_tab_name = [{'id_gender': 'Пол',
                              'name_group_siz': 'Наименование группы'}]
        return self.order, list_tab_name

    def get_data_list(self=siz_mod.GroupSiz):
        order = ['id', 'id_gender', 'name_group_siz', 'access_status']
        data = []
        if current_user.status_user == 'root':
            select = self.query.order_by(self.name_group_siz.asc()).limit(self.in_page).\
                offset(self.page * self.in_page).all()
            count = self.query.count()
            for item in select:
                data.append({'id': item.id,
                             'id_gender': work_log.ActionSTDGender.get_gender(id_item=item.id_gender),
                             'name_group_siz': item.name_group_siz,
                             'access_status': item.access_status})
        else:
            select = self.query.order_by(self.name_group_siz.asc()).filter(or_(self.access_status == current_user.access_user,
                                       self.access_status == 'all')).limit(self.in_page).\
                offset(self.page * self.in_page)
            count = self.query.filter(or_(self.access_status == current_user.access_user,
                                          self.access_status == 'all')).count()
            for item in select:
                data.append({'id': item.id,
                             'id_gender': work_log.ActionSTDGender.get_gender(id_item=item.id_gender),
                             'name_group_siz': item.name_group_siz})
        return data, order, count


class ActionAllSiz(siz_mod.AllSiz):
    def get_to_edit(self=siz_mod.AllSiz, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        order = ['id', 'id_gender_siz', 'siz_name', 'ott', 'price', 'id_type', 'id_season', 'id_type_size',
                 'name_to_order']
        data = []
        drop_field = []
        def_drop = []
        list_tab_name = [{'id_gender_siz': 'Пол',
                          'siz_name': 'Наименование СИЗ',
                          'ott': 'ОТТ',
                          'price': 'Цена',
                          'id_type': 'ед. изм.',
                          'id_season': 'Сезон',
                          'id_type_size': 'Размерность',
                          'name_to_order': 'Наименование для годовой заявки'}]
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field = [{'id_gender_siz': 'dropField',
                       'siz_name': 'inputField',
                       'ott': 'inputField',
                       'price': 'floatField',
                       'id_type': 'dropField',
                       'id_season': 'dropField',
                       'id_type_size': 'dropField',
                       'name_to_order': 'inputField'}]
        drop_field, def_drop = drop.generate_drop('AllSiz', id_edit)
# 'id_gender_siz': work_log.ActionSTDGender.get_gender(id_item=select.id_gender_siz),
# ActionSTDType.get_type(id_item=select.id_type)
# ActionSTDSeason.get_season(id_item=select.id_season)
# ActionSTDTypeSize.get_type_size(id_item=select.id_type_size)
        data.append({'id': select.id,
                     'id_gender_siz': select.id_gender_siz,
                     'siz_name': select.siz_name,
                     'ott': select.ott,
                     'price': select.price,
                     'id_type': select.id_type,
                     'id_season': select.id_season,
                     'id_type_size': select.id_type_size,
                     'name_to_order': select.name_to_order})
        return order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_all_siz(self=siz_mod.AllSiz):
        item = []
        respon = []
        field = ({'name': 'siz_name', 'item': self.siz_name, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'ott', 'item': self.ott, 'type': 'string', 'min_len': 1, 'max_len': 120})
        item.append({'field': field})
        field = ({'name': 'price', 'item': self.price, 'type': 'float', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        field = ({'name': 'name_to_order', 'item': self.name_to_order, 'type': 'string', 'min_len': 1, 'max_len': 120})
        item.append({'field': field})
        valid = validation(item)
        select = siz_mod.AllSiz.query.filter_by(siz_name=self.siz_name).filter_by(ott=self.ott).count()
        if select > 1:
            valid.update({'siz_name': 'СИЗ с таким наименованием и ОТТ уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_head_name(self=siz_mod.AllSiz):
        order = ['id', 'id_gender_siz', 'siz_name', 'ott', 'price', 'id_type', 'id_season', 'id_type_size',
                 'name_to_order']
        return order, self.list_tab_name

    def get_data_list(self=siz_mod.AllSiz):
        order = ['id', 'id_gender_siz', 'siz_name', 'ott', 'price', 'id_type', 'id_season', 'id_type_size',
                 'name_to_order']
        data = []
        select_all_siz = self.query.order_by(self.siz_name.asc()).limit(self.in_page).offset(self.page * self.in_page).all()
        count = self.query.count()
        for item in select_all_siz:
            std_gender = STDGender.query.filter_by(id=item.id_gender_siz).first()
            if std_gender:
                gender = std_gender.gender
            else:
                gender = ''
            std_type = siz_mod.STDType.query.filter_by(id=item.id_type).first()
            if std_type:
                types = std_type.type
            else:
                types = ''
            std_type_size = siz_mod.STDTypeSize.query.filter_by(id=item.id_type_size).first()
            if std_type_size:
                type_size = std_type_size.type_size
            else:
                type_size = ''
            std_season = siz_mod.STDSeason.query.filter_by(id=item.id_season).first()
            if std_season:
                season = std_season.season
            else:
                season = ''
            data.append({'id': item.id,
                         'id_gender_siz': gender,
                         'siz_name': item.siz_name,
                         'ott': item.ott,
                         'price': item.price,
                         'id_type': types,
                         'id_season': season,
                         'id_type_size': type_size,
                         'name_to_order': item.name_to_order})
        return data, order, count

    def get_to_add(self=siz_mod.AllSiz):
        list_tab_name = [{'id_gender_siz': 'Пол',
                          'siz_name': 'Наименование СИЗ',
                          'ott': 'ОТТ',
                          'price': 'Цена',
                          'id_type': 'ед. изм.',
                          'id_season': 'Сезон',
                          'id_type_size': 'Размерность',
                          'name_to_order': 'Наименование для годовой заявки'}]
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field = [{'id_gender_siz': 'dropField',
                       'siz_name': 'inputField',
                       'ott': 'inputField',
                       'price': 'floatField',
                       'id_type': 'dropField',
                       'id_season': 'dropField',
                       'id_type_size': 'dropField',
                       'name_to_order': 'inputField'}]
        drop_field, def_drop = drop.generate_drop('AllSiz', '')
        data = [{'id': -1,
                 'id_gender_siz': '',
                 'siz_name': '',
                 'ott': '',
                 'price': '',
                 'id_type': '',
                 'id_season': '',
                 'id_type_size': '',
                 'name_to_order': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def add_all_siz(self=siz_mod.AllSiz):
        item = []
        respon = []
        field = ({'name': 'siz_name', 'item': self.siz_name, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'ott', 'item': self.ott, 'type': 'string', 'min_len': 1, 'max_len': 120})
        item.append({'field': field})
        field = ({'name': 'price', 'item': self.price, 'type': 'float', 'min_len': 1, 'max_len': 20})
        item.append({'field': field})
        field = ({'name': 'name_to_order', 'item': self.name_to_order, 'type': 'string', 'min_len': 1, 'max_len': 120})
        item.append({'field': field})
        valid = validation(item)
        select = siz_mod.AllSiz.query.filter_by(siz_name=self.siz_name).filter_by(ott=self.ott).count()
        if select > 2:
            valid.update({'siz_name': 'СИЗ с таким наименованием и ОТТ уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSizInGroup(siz_mod.SizInGroup):
    def get_to_edit(self=siz_mod.SizInGroup, id_edit=None):
        order = ['id', 'order_get', 'paragraph', 'id_siz', 'quantity', 'term']
        data = []
        def_drop = []
        item_siz_in_group = self.query.filter_by(id=id_edit).first()
        # all_siz = gr_siz_mod.AllSiz.query.join(gr_siz_mod.SizInGroup).filter(gr_siz_mod.SizInGroup.id == id_master).first()
        # type of field: inputField, checkList, dropField, dateField, intField, floatField
        type_field = [{'order_get': 'inputField',
                       'paragraph': 'inputField',
                       'id_siz': 'dropField',
                       'quantity': 'intField',
                       'term': 'intField'}]
        drop_field, def_drop = drop.generate_drop('SizInGroup', item_siz_in_group.id_group_siz)
        item_all_siz = siz_mod.AllSiz.query.filter_by(id=item_siz_in_group.id_siz).first()
        data.append({'id': item_siz_in_group.id,
                     'order_get': item_siz_in_group.order_get,
                     'paragraph': item_siz_in_group.paragraph,
                     'id_siz': item_all_siz.id,
                     'quantity': item_siz_in_group.quantity,
                     'term': item_siz_in_group.term})
        return order, data, self.list_tab_name, type_field, drop_field, def_drop


    def edit_siz_in_group(self=siz_mod.SizInGroup):
        item = []
        respon = []
        field = ({'name': 'order_get', 'item': self.order_get, 'type': 'string', 'min_len': 4, 'max_len': 60})
        item.append({'field': field})
        field = ({'name': 'paragraph', 'item': self.paragraph, 'type': 'string', 'min_len': 1, 'max_len': 60})
        item.append({'field': field})
        field = ({'name': 'quantity', 'item': self.quantity, 'type': 'integer', 'min_len': 1, 'max_len': 4})
        item.append({'field': field})
        field = ({'name': 'term', 'item': self.term, 'type': 'integer', 'min_len': 1, 'max_len': 4})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def valid(self=siz_mod.SizInGroup):
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        return respon

    def get_head_name(self=siz_mod.SizInGroup):
        order = ['id', 'order_get', 'paragraph', 'id_siz', 'quantity', 'term']
        return order, self.list_tab_name

    def get_data_list(self=siz_mod.SizInGroup, id_group=None):
        order = ['id', 'order_get', 'paragraph', 'id_siz', 'quantity', 'term']
        data = []
        count = self.query.filter_by(id_group_siz=id_group).count()
        select = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.siz_name.asc()). \
            join(siz_mod.SizInGroup, siz_mod.SizInGroup.id_group_siz == id_group).\
            filter(siz_mod.AllSiz.id == siz_mod.SizInGroup.id_siz). \
            limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            siz_in_group = siz_mod.SizInGroup.query. \
                filter(and_(siz_mod.SizInGroup.id_siz == item.id, siz_mod.SizInGroup.id_group_siz == id_group)).first()
            data.append({'id': siz_in_group.id,
                         'order_get': siz_in_group.order_get,
                         'paragraph': siz_in_group.paragraph,
                         'id_siz': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) + ') ' +
                                   item.siz_name + ' (ОТТ: "' + item.ott + '")',
                         'quantity': siz_in_group.quantity,
                         'term': siz_in_group.term})
        return data, order, count

    def get_to_add(self=siz_mod.SizInGroup, id_master=-1):
        order = ['id', 'id_siz']
        data = []
        list_tab_name = []
        type_field = []
        def_drop = []
        list_tab_name.append({'id_siz': 'Наименование'})
        # type of field: inputField, checkList, dropField, dateField
        type_field.append({'id_siz': 'checkList'})
        check_list = drop.generate_check_list('siz_in_group', id_master)
        data.append({'id': -1, 'id_siz': ''})
        return order, data, list_tab_name, type_field, check_list, def_drop

    def add_siz_in_group(self=siz_mod.SizInGroup):
        item = []
        respon = []
        field = ({'name': 'order_get', 'item': self.order_get, 'type': 'string', 'min_len': 4, 'max_len': 60})
        item.append({'field': field})
        field = ({'name': 'paragraph', 'item': self.paragraph, 'type': 'string', 'min_len': 1, 'max_len': 60})
        item.append({'field': field})
        field = ({'name': 'quantity', 'item': self.quantity, 'type': 'integer', 'min_len': 1, 'max_len': 4})
        item.append({'field': field})
        field = ({'name': 'term', 'item': self.term, 'type': 'integer', 'min_len': 1, 'max_len': 4})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionGroupSizToReplace(siz_mod.GroupSizToReplace):
    def get_head_name(self=siz_mod.GroupSizToReplace):
        order = ['id', 'id_siz']
        list_tab_name = []
        list_tab_name.append({'id_siz': 'Наименование СИЗ'})
        return list_tab_name, order

    def get_data_list(self=siz_mod.GroupSizToReplace):
        order = ['id', 'id_siz']
        data = []
        select = siz_mod.GroupSizToReplace.query.\
            join(siz_mod.AllSiz, siz_mod.AllSiz.id == self.id_siz). \
            order_by(siz_mod.AllSiz.siz_name.asc()).\
            limit(self.in_page).offset(self.page * self.in_page).all()
        count = siz_mod.GroupSizToReplace.query.\
            join(siz_mod.AllSiz, siz_mod.AllSiz.id == self.id_siz). \
            order_by(siz_mod.AllSiz.siz_name.asc()).count()
        for item in select:
            select_all_siz = siz_mod.AllSiz.query.filter_by(id=item.id_siz).first()
            data.append({'id': item.id,
                         'id_siz': '(' + work_log.ActionSTDGender.get_gender(id_item=select_all_siz.id_gender_siz) +
                                   ') ' + select_all_siz.siz_name + ' (ОТТ: "' + select_all_siz.ott + '")'})
        return data, order, count

    def get_to_add(self=siz_mod.GroupSizToReplace):
        order = ['id', 'id_siz']
        data = []
        list_tab_name = []
        type_field = []
        def_drop = []
        list_tab_name.append({'id_siz': 'Наименование'})
        # type of field: inputField, checkList, dropField, dateField
        type_field.append({'id_siz': 'checkList'})
        check_list = drop.generate_check_list('group_siz_to_replace')
        data.append({'id': -1, 'id_siz': ''})
        return order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=siz_mod.GroupSizToReplace):
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        return respon


class ActionReplacementSiz(siz_mod.ReplacementSiz):
    def get_head_name(self=siz_mod.ReplacementSiz):
        order = ['id', 'id_siz']
        list_tab_name = [{'id_siz': 'Наименование альтернативных СИЗ'}]
        return list_tab_name, order

    def get_data_list(self=siz_mod.ReplacementSiz, id_master_siz=None):
        order = ['id', 'id_siz']
        data = []
        select = self.query.\
            filter(siz_mod.ReplacementSiz.id_group_siz_replace == id_master_siz). \
            join(siz_mod.AllSiz, siz_mod.AllSiz.id == self.id_siz). \
            order_by(siz_mod.AllSiz.siz_name.asc()). \
            limit(self.in_page).offset(self.page * self.in_page).all()
        count = self.query.\
            filter(siz_mod.ReplacementSiz.id_group_siz_replace == id_master_siz). \
            join(siz_mod.AllSiz, siz_mod.AllSiz.id == self.id_siz). \
            order_by(siz_mod.AllSiz.siz_name.asc()).count()
        for item in select:
            select_all_siz = siz_mod.AllSiz.query.filter_by(id=item.id_siz).first()
            data.append({'id': item.id,
                         'id_siz': '(' + work_log.ActionSTDGender.get_gender(id_item=select_all_siz.id_gender_siz) +
                                   ') ' + select_all_siz.siz_name + ' (ОТТ: "' + select_all_siz.ott + '")'})
        return data, order, count

    def get_to_add(self=siz_mod.ReplacementSiz, id_master=-1):
        order = ['id', 'id_siz']
        data = []
        list_tab_name = []
        type_field = []
        def_drop = []
        list_tab_name.append({'id_siz': 'Наименование'})
        # type of field: inputField, checkList, dropField, dateField
        type_field.append({'id_siz': 'checkList'})
        check_list = drop.generate_check_list('replacement_siz', id_master)
        data.append({'id': -1, 'id_siz': ''})
        return order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=siz_mod.ReplacementSiz):
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        return respon


class ActionCertificateSiz(siz_mod.AllSiz):
    def get_head_name(self=siz_mod.AllSiz):
        order = ['id', 'siz_name', 'certificate', 'end_certificate']
        list_tab_name = [{'siz_name': 'Наименование СИЗ',
                          'certificate': 'Наименование сертификата',
                          'end_certificate': 'Действителен до'}]
        return list_tab_name, order

    def get_data_list(self=siz_mod.AllSiz):
        order = ['id', 'siz_name', 'certificate', 'end_certificate']
        data = []
        select_all_siz = self.query.order_by(self.siz_name.asc()).limit(self.in_page).offset(
            self.page * self.in_page).all()
        count = self.query.count()
        for item in select_all_siz:
            if item.end_certificate:
                test_date = datetime.datetime.strptime(str(item.end_certificate), '%Y-%m-%d').date()
                date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                date_to_show = item.end_certificate
            data.append({'id': item.id,
                         'siz_name': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz) +
                                     ') ' + item.siz_name + ' (ОТТ: "' + item.ott + '")',
                         'certificate': item.certificate,
                         'end_certificate': date_to_show})
        return data, order, count

    def get_to_edit(self=siz_mod.AllSiz, id_edit=None):
        select_all_siz = self.query.filter_by(id=id_edit).first()
        order = ['id', 'certificate', 'end_certificate']
        data = []
        list_tab_name = []
        type_field = []
        drop_field = []
        def_drop = []
        name_in_title = '(' + work_log.ActionSTDGender.get_gender(id_item=select_all_siz.id_gender_siz) +\
                        ') ' + select_all_siz.siz_name + ' (ОТТ: "' + select_all_siz.ott + '")'
        list_tab_name.append({'certificate': 'Наименование сертификата'})
        list_tab_name.append({'end_certificate': 'действителен до'})
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field.append({'certificate': 'inputField'})
        type_field.append({'end_certificate': 'dateField'})
        if select_all_siz.end_certificate:
            end_certificate = select_all_siz.end_certificate.strftime("%Y-%m-%d")
        else:
            end_certificate = datetime.datetime.now().strftime("%Y-%m-%d")
        data.append({'id': select_all_siz.id,
                     'certificate': select_all_siz.certificate,
                     'end_certificate': end_certificate})
        return order, data, list_tab_name, type_field, drop_field, def_drop, name_in_title

    def edit_record(self=siz_mod.AllSiz):
        item = []
        respon = []
        field = ({'name': 'siz_name', 'item': self.certificate, 'type': 'string', 'min_len': 0, 'max_len': 60})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDType(siz_mod.STDType):
    def get_type(self=siz_mod.STDType, id_item=None):
        types = ''
        if id_item:
            std_type = self.query.filter_by(id=id_item).first()
            if std_type:
                types = std_type.type
        return types

    def add_stdtype(self=siz_mod.STDType):
        item = []
        respon = []
        field = ({'name': 'type', 'item': self.type, 'type': 'string', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = siz_mod.STDType.query.filter_by(type=self.type).count()
        if select > 0:
            valid.update({'item': 'Данный тип СИЗ уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDTypeSize(siz_mod.STDTypeSize):
    def get_type_size(self=siz_mod.STDTypeSize, id_item=None):
        type_size = ''
        if id_item:
            std_type_size = self.query.filter_by(id=id_item).first()
            if std_type_size:
                type_size = std_type_size.type_size
        return type_size

    def add_stdtype_size(self=siz_mod.STDTypeSize):
        item = []
        respon = []
        field = ({'name': 'type_size', 'item': self.type_size, 'type': 'string', 'min_len': 1, 'max_len': 16})
        item.append({'field': field})
        valid = validation(item)
        select = siz_mod.STDTypeSize.query.filter_by(type_size=self.type_size).count()
        if select > 0:
            valid.update({'item': 'Тип размера уже уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDSeason(siz_mod.STDSeason):
    def get_season(self=siz_mod.STDSeason, id_item=None):
        season = ''
        if id_item:
            std_season = self.query.filter_by(id=id_item).first()
            if std_season:
                season = std_season.season
        return season

    def add_stdseason(self=siz_mod.STDSeason):
        item = []
        respon = []
        field = ({'name': 'season', 'item': self.season, 'type': 'string', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = siz_mod.STDSeason.query.filter_by(season=self.season).count()
        if select > 0:
            valid.update({'item': 'Сезон уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
