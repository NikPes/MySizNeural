from app import db
from flask_login import current_user
from sqlalchemy import or_, and_

# from models.division_models import Division, AllPosition, DivPosWorking
import models.division_models as div_mod
import models.group_siz_models as siz_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionDivision(div_mod.Division):
    def get_head_name(self=div_mod.Division):
        if current_user.status_user == 'root':
            list_tab_name = [{'division': 'Служба',
                              'warehouse_number': 'Склад',
                              'access_status': 'Доступ'}]
        else:
            list_tab_name = [{'division': 'Служба',
                              'warehouse_number': 'Склад'}]
        return self.order, list_tab_name

    def get_data_list(self=div_mod.Division):
        data = []
        if current_user.status_user == 'root':
            select = self.query.order_by(self.division.asc()).limit(self.in_page).offset(self.page * self.in_page).all()
            count = self.query.count()
            for item in select:
                data.append({'id': item.id,
                             'division': item.division,
                             'warehouse_number': item.warehouse_number,
                             'access_status': item.access_status})
        else:
            select = self.query.order_by(self.division.asc()).\
                filter(or_(self.access_status == current_user.access_user,
                           self.access_status == 'all')).\
                limit(self.in_page).offset(self.page*self.in_page)
            count = self.query.order_by(self.division.asc()).\
                filter(or_(self.access_status == current_user.access_user,
                           self.access_status == 'all')).count()
            for item in select:
                data.append({'id': item.id,
                             'division': item.division,
                             'warehouse_number': item.warehouse_number})
        return self.order, data, count

    def get_to_add(self=div_mod.Division):
        drop_field = []
        def_drop = []
        if current_user.status_user == 'root':
            list_tab_name = [{'division': 'Служба',
                              'warehouse_number': 'Склад',
                              'access_status': 'Доступ'}]
            # type of field: inputField, intField, floatField, checkList, dropField, dateField
            type_field = [{'division': 'inputField',
                           'warehouse_number': 'inputField',
                           'access_status': 'inputField'}]
            data = [{'id': -1, 'division': '',
                     'access_status': ''}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        elif current_user.status_user == 'admin':
            list_tab_name = [{'division': 'Служба',
                              'warehouse_number': 'Склад'}]
            # type of field: inputField, intField, floatField, checkList, dropField, dateField
            type_field = [{'division': 'inputField',
                           'warehouse_number': 'inputField'}]
            data = [{'id': -1, 'division': ''}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        else:
            return 'error'

    def new_records(self=div_mod.Division):
        item = []
        field = ({'name': 'division', 'item': self.division, 'type': 'string', 'min_len': 4, 'max_len': 150})
        item.append({'field': field})
        field = ({'name': 'warehouse_number', 'item': self.warehouse_number, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        field = ({'name': 'access_status', 'item': self.access_status, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = div_mod.Division.query.filter_by(division=self.division).count()
        if 0 < select:
            valid.update({'division': 'Служба уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=div_mod.Division, id_edit=None):
        drop_field = []
        def_drop = []
        select = self.query.filter_by(id=id_edit).first()
        if current_user.status_user == 'root':
            list_tab_name = [{'division': 'Наименование службы',
                              'warehouse_number': 'Склад',
                              'access_status': 'Доступ'}]
            # type of field: inputField, checkList, dropField
            type_field = [{'division': 'inputField',
                           'warehouse_number': 'inputField',
                           'access_status': 'inputField'}]
            data = [{'id': select.id,
                     'division': select.division,
                     'warehouse_number': select.warehouse_number,
                     'access_status': select.access_status}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        elif current_user.status_user == 'admin':
            list_tab_name = [{'division': 'Наименование',
                              'warehouse_number': 'Склад'}]
            type_field = [{'division': 'inputField',
                           'warehouse_number': 'inputField'}]
            data = [{'id': select.id,
                     'division': select.division,
                     'warehouse_number': select.warehouse_number}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        else:
            return 'error'

    def edit_records(self=div_mod.Division):
        item = []
        field = ({'name': 'division', 'item': self.division, 'type': 'string', 'min_len': 4, 'max_len': 150})
        item.append({'field': field})
        field = ({'name': 'warehouse_number', 'item': self.warehouse_number, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        field = ({'name': 'access_status', 'item': self.access_status, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = div_mod.Division.query.filter_by(division=self.division).all()
        for item in select:
            if item.id != self.id:
                valid.update({'division': 'Служба уже существует'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]

    def get_name_division(self=div_mod.Division, id_item=None):
        name_division = ''
        if id_item:
            if self.query.filter_by(id=id_item).first():
                division = self.query.filter_by(id=id_item).first()
                name_division = division.division
        return name_division


class ActionAllPosition(div_mod.AllPosition):
    def get_head_name(self=div_mod.AllPosition):
        if current_user.status_user == 'root':
            list_tab_name = [{'position': 'Должность',
                              'id_meaning_pos': 'Персонал',
                              'id_position_type': 'Тип',
                              'id_group_siz': 'Группа СИЗ',
                              'access_status': 'Доступ'}]
        else:
            list_tab_name = [{'position': 'Должность',
                              'id_meaning_pos': 'Персонал',
                              'id_position_type': 'Тип',
                              'id_group_siz': 'Группа СИЗ'}]
        return self.order, list_tab_name

    def get_data_list(self=div_mod.AllPosition):
        data = []
        if current_user.status_user == 'root':
            select = self.query.\
                order_by(self.position.asc()).\
                limit(self.in_page).\
                offset(self.page * self.in_page).\
                all()
            count = self.query.count()
        else:
            select = self.query.\
                filter(or_(self.access_status == current_user.access_user, self.access_status == 'all')).\
                order_by(self.position.asc()).\
                limit(self.in_page).\
                offset(self.page * self.in_page).\
                all()
            count = self.query.filter_by(access_status=current_user.access_user).count()
        for item in select:
            meaning_show, pos_type_show, group_siz_show = ActionAllPosition.get_show_info(item)
            if current_user.status_user == 'root':
                data.append({'id': item.id,
                             'position': item.position,
                             'id_meaning_pos': meaning_show,
                             'id_position_type': pos_type_show,
                             'id_group_siz': group_siz_show,
                             'access_status': item.access_status})
            else:
                data.append({'id': item.id,
                             'position': item.position,
                             'id_meaning_pos': meaning_show,
                             'id_position_type': pos_type_show,
                             'id_group_siz': group_siz_show})
        return self.order, data, count

    def get_to_add(self=div_mod.AllPosition):
        if current_user.status_user == 'root':
            list_tab_name = [{'position': 'Наименование',
                              'id_meaning_pos': 'Персонал',
                              'id_position_type': 'Тип',
                              'id_group_siz': 'Группа СИЗ',
                              'access_status': 'Доступ'}]
            # type of field: inputField, checkList, dropField, dateField
            drop_field, def_drop = drop.generate_drop('all_position')
            type_field = [{'position': 'inputField',
                           'id_meaning_pos': 'dropField',
                           'id_position_type': 'dropField',
                           'id_group_siz': 'dropField',
                           'access_status': 'inputField'}]
            data = [{'id': -1,
                     'position': '',
                     'id_meaning_pos': '',
                     'id_position_type': '',
                     'id_group_siz': '',
                     'access_status': ''}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        elif current_user.status_user == 'admin':
            list_tab_name = [{'position': 'Наименование',
                              'id_meaning_pos': 'Персонал',
                              'id_position_type': 'Тип',
                              'id_group_siz': 'Группа СИЗ'}]
            # type of field: inputField, checkList, dropField, dateField
            drop_field, def_drop = drop.generate_drop('all_position')
            type_field = [{'position': 'inputField',
                           'id_meaning_pos': 'dropField',
                           'id_position_type': 'dropField',
                           'id_group_siz': 'dropField'}]
            data = [{'id': -1,
                     'position': '',
                     'id_meaning_pos': '',
                     'id_position_type': '',
                     'id_group_siz': ''}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        else:
            return 'error'

    def new_records(self=div_mod.AllPosition):
        item = []
        field = ({'name': 'position', 'item': self.position, 'type': 'string', 'min_len': 4, 'max_len': 100})
        item.append({'field': field})
        valid = validation(item)
        select = div_mod.AllPosition.query.\
            filter(and_(div_mod.AllPosition.position == self.position,
                        div_mod.AllPosition.access_status == self.access_status)).count()
        if select > 0:
            valid.update({'position': 'Должность уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=div_mod.AllPosition, id_edit=None):
        if current_user.status_user == 'root':
            select = self.query.filter_by(id=id_edit).first()
            drop_field, def_drop = drop.generate_drop('all_position', id_edit)
            meaning_show, pos_type_show, group_siz_show = ActionAllPosition.get_show_info(select)
            list_tab_name = [{'position': 'Наименование',
                              'id_meaning_pos': 'Персонал',
                              'id_position_type': 'Тип',
                              'id_group_siz': 'Группа СИЗ',
                              'access_status': 'Доступ'}]
            # type of field: inputField, checkList, dropField, dateField
            type_field = [{'position': 'inputField',
                           'id_meaning_pos': 'dropField',
                           'id_position_type': 'dropField',
                           'id_group_siz': 'dropField',
                           'access_status': 'inputField'}]
            data = [{'id': select.id,
                     'position': select.position,
                     'id_meaning_pos': select.id_meaning_pos,
                     'id_position_type': select.id_position_type,
                     'id_group_siz': group_siz_show,
                     'access_status': select.access_status}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop

        elif current_user.status_user == 'admin':
            select = self.query.filter_by(id=id_edit).first()
            drop_field, def_drop = drop.generate_drop('all_position', id_edit)
            meaning_show, pos_type_show, group_siz_show = ActionAllPosition.get_show_info(select)
            list_tab_name = [{'position': 'Наименование',
                              'id_meaning_pos': 'Персонал',
                              'id_position_type': 'Тип',
                              'id_group_siz': 'Группа СИЗ'}]
            # type of field: inputField, checkList, dropField, dateField
            type_field = [{'position': 'inputField',
                           'id_meaning_pos': 'dropField',
                           'id_position_type': 'dropField',
                           'id_group_siz': 'dropField'}]
            data = [{'id': select.id,
                     'position': select.position,
                     'id_meaning_pos': meaning_show,
                     'id_position_type': pos_type_show,
                     'id_group_siz': group_siz_show}]
            return self.order, data, list_tab_name, type_field, drop_field, def_drop
        else:
            return 'error'

    def edit_records(self=div_mod.AllPosition):
        item = []
        field = ({'name': 'position', 'item': self.position, 'type': 'string', 'min_len': 4, 'max_len': 100})
        item.append({'field': field})
        valid = validation(item)
        select = div_mod.AllPosition.query.\
            filter(and_(div_mod.AllPosition.position == self.position,
                        div_mod.AllPosition.access_status == current_user.access_user)).\
            all()
        for item in select:
            if item.id != self.id:
                valid.update({'position': 'Должность уже существует'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]

    def get_position_in_div(self=div_mod.AllPosition, type_position=None, id_division=None):
        select_type_pos = None
        if type_position:
            select_type_pos = div_mod.STDPosType.query.filter_by(pos_type=type_position).first()
        if select_type_pos:
            id_type = select_type_pos.id
            if id_division:
                if current_user.access_user == 'root':
                    list_position = self.query.order_by(self.position.asc()).\
                        join(div_mod.DivPosition, div_mod.DivPosition.id_division == id_division).\
                        filter(and_(self.id_position_type == id_type,
                                    self.id == div_mod.DivPosition.id_position)).\
                        all()
                else:
                    list_position = self.query.order_by(self.position.asc()).\
                        join(div_mod.DivPosition, div_mod.DivPosition.id_division == id_division). \
                        filter(and_(self.id_position_type == id_type,
                                    self.id == div_mod.DivPosition.id_position,
                                    self.access_status == current_user.access_user)). \
                        all()
            else:
                if current_user.access_user == 'root':
                    list_position = self.query.order_by(div_mod.AllPosition.position.asc()).\
                        filter(self.id_position_type == id_type). \
                        all()
                else:
                    list_position = div_mod.AllPosition.query.order_by(div_mod.AllPosition.position.asc()).\
                        filter(self.id_position_type == id_type,
                               self.access_status == current_user.access_user). \
                        all()
        else:
            if current_user.access_user == 'root':
                list_position = self.query.order_by(div_mod.AllPosition.position.asc()).all()
            else:

                list_position = div_mod.AllPosition.query.order_by(div_mod.AllPosition.position.asc()).\
                    filter(self.access_status == current_user.access_user).\
                    all()
        return list_position

    def get_show_info(self=div_mod.AllPosition):
        if div_mod.STDMeaningPos.query.filter_by(id=self.id_meaning_pos).first():
            meaning = div_mod.STDMeaningPos.query.filter_by(id=self.id_meaning_pos).first()
            meaning_show = meaning.meaning
        else:
            meaning_show = None

        if div_mod.STDPosType.query.filter_by(id=self.id_position_type).first():
            pos_type = div_mod.STDPosType.query.filter_by(id=self.id_position_type).first()
            pos_type_show = pos_type.pos_type
        else:
            pos_type_show = None

        if siz_mod.GroupSiz.query.filter_by(id=self.id_group_siz).first():
            group_siz = siz_mod.GroupSiz.query.filter_by(id=self.id_group_siz).first()
            group_siz_show = group_siz.name_group_siz
        else:
            group_siz_show = None
        return meaning_show, pos_type_show, group_siz_show


class ActionDivPosition(div_mod.DivPosition):
    def new_records(self=div_mod.DivPosition):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]

    def get_head_name(self=div_mod.DivPosition, id_div=None):
        if id_div:
            select_div = div_mod.Division.query.filter_by(id=id_div).first()
            show_div = select_div.division
            list_tab_name = [{'id_position': 'Должности в ' + show_div}]
        else:
            list_tab_name = [{'id_position': 'Должности в службе'}]
        return self.order, list_tab_name

    def get_data_list(self=div_mod.DivPosition, id_div=None):
        data = []
        count = self.query.filter_by(id_division=id_div).count()
        select = self.query.filter_by(id_division=id_div).limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            all_position = div_mod.AllPosition.query.filter_by(id=item.id_position).first()
            data.append({'id': item.id, 'id_position': all_position.position})
        return self.order, data, count

    def get_to_edit(self=div_mod.DivPosition, id_edit=None):
        current_pos = self.query.filter_by(id=id_edit).first()
        list_tab_name = [{'id_position': 'Наименование'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_position': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('pos_working', id_edit)
        position = div_mod.AllPosition.query.filter_by(id=current_pos.id_position).first()
        data = [{'id': current_pos.id,
                 'id_position': position.position}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=div_mod.DivPosition):
        valid = {}
        valid.update({'valid': True})
        count = div_mod.DivPosition.query.filter_by(id_division=self.id_division,
                                                    id_position=self.id_position).count()
        if 1 < count:
            valid.update({'id_position': 'Должность в службе уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]

    def get_to_add(self=div_mod.DivPosition, id_master=None):
        def_drop = []
        list_tab_name = [{'id_position': 'Наименование'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_position': 'checkList'}]
        check_list = drop.generate_check_list('pos_working', id_master)
        data = [{'id': -1,
                 'id_position': ''}]
        return self.order, data, list_tab_name, type_field, check_list, def_drop


class ActionSTDMeaningPos(div_mod.STDMeaningPos):
    def edit_records(self=div_mod.STDMeaningPos):
        item = []
        field = ({'name': 'meaning', 'item': self.meaning, 'type': 'string', 'min_len': 3, 'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = div_mod.STDMeaningPos.query.filter_by(meaning=self.meaning).count()
        if select > 0:
            valid.update({'item': 'Персонал уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDPosType(div_mod.STDPosType):
    def new_records(self=div_mod.STDPosType):
        item = []
        field = ({'name': 'pos_type', 'item': self.pos_type, 'type': 'string', 'min_len': 3, 'max_len': 16})
        item.append({'field': field})
        valid = validation(item)
        select = div_mod.STDPosType.query.filter_by(pos_type=self.pos_type).count()
        if select > 0:
            valid.update({'item': 'Тип профессии уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]
