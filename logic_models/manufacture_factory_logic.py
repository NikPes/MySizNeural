from app import db
import datetime
from flask_login import current_user

import models.admission_order_models as ad_order_mod
import models.manufacture_factory_models as fac_mod
import models.division_models as div_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionManufactureFactory(fac_mod.ManufactureFactory):
    def get_head_name(self=fac_mod.ManufactureFactory):
        return self.order, self.list_tab_name

    def get_data_list(self=fac_mod.ManufactureFactory):
        data = []
        count = self.query.count()
        select = self.query.order_by(fac_mod.ManufactureFactory.name_factory.asc()).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            select_type_show = 'None'
            if ad_order_mod.STDTypeOrder.query.filter_by(id=item.id_type_order).first():
                select_type = ad_order_mod.STDTypeOrder.query.filter_by(id=item.id_type_order).first()
                select_type_show = select_type.name_type_order
            data.append({'id': item.id,
                         'name_factory': item.name_factory,
                         'id_type_order': select_type_show,
                         'on_show': 'Отобразить' if item.on_show is True else 'Скрыть'})
        return self.order, data, count

    def get_to_add(self=fac_mod.ManufactureFactory):
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'name_factory': 'inputField',
                       'id_type_order': 'dropField',
                       'on_show': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('ManufactureFactory')
        data = [{'id': -1,
                 'name_factory': '',
                 'id_type_order': '',
                 'on_show': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=fac_mod.ManufactureFactory):
        item = []
        send_data = []
        field = ({'name': 'name_factory', 'item': self.name_factory, 'type': 'string', 'min_len': 4, 'max_len': 256})
        item.append({'field': field})

        valid = validation(item)
        select_tab = fac_mod.ManufactureFactory.query.\
            filter(fac_mod.ManufactureFactory.name_factory == self.name_factory).count()
        if 0 < select_tab:
            valid.update({'name_factory': 'Наименование производственного фактора уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data

    def get_to_edit(self=fac_mod.ManufactureFactory, id_edit=None):
        data = []
        drop_field = []
        def_drop = []
        if fac_mod.ManufactureFactory.query.get(id_edit):
            select_factory = fac_mod.ManufactureFactory.query.get(id_edit)
            # type of field: inputField, intField, floatField, checkList, dropField, dateField
            type_field = [{'name_factory': 'inputField',
                           'id_type_order': 'dropField',
                           'on_show': 'dropField'}]
            drop_field, def_drop = drop.generate_drop('ManufactureFactory')
            data = [{'id': -1,
                     'name_factory': select_factory.name_factory,
                     'id_type_order': select_factory.id_type_order,
                     'on_show': 'Отобразить' if select_factory.on_show is True else 'Скрыть'}]

        return self.order, data, self.list_tab_name, self.type_field, drop_field, def_drop

    def edit_records(self=fac_mod.ManufactureFactory):
        item = []
        send_data = []
        field = ({'name': 'name_factory', 'item': self.name_factory, 'type': 'string', 'min_len': 4, 'max_len': 256})
        item.append({'field': field})

        valid = validation(item)
        select_tab = fac_mod.ManufactureFactory.query.\
            filter_by(name_factory=self.name_factory).count()
        if 1 < select_tab:
            valid.update({'name_factory': 'Наименование производственного фактора уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data


class ActionSafetyMeasures(fac_mod.SafetyMeasures):
    def get_head_name(self=fac_mod.SafetyMeasures):
        return self.order, self.list_tab_name

    def get_data_list(self=fac_mod.SafetyMeasures):
        data = []
        count = self.query.count()
        select = self.query.\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            select_theme = fac_mod.STDThemeMeasures.query.get(item.id_theme_measures)
            select_section = fac_mod.STDSectionInMeasures.query.get(item.id_section_in_measures)
            data.append({'id': item.id,
                         '#id#': '#' + str(item.id) + '#',
                         'note_measures': item.note_measures,
                         'id_theme_measures': select_theme.theme_measures,
                         'id_section_in_measures': select_section.name_section})
        return self.order, data, count

    def get_to_add(self=fac_mod.SafetyMeasures):
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'note_measures': 'inputField',
                       'id_theme_measures': 'dropField',
                       'id_section_in_measures': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('SafetyMeasures')
        data = [{'id': -1,
                 'note_measures': '',
                 'id_theme_measures': '',
                 'id_section_in_measures': ''}]
        def_drop = []
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=fac_mod.SafetyMeasures):
        item = []
        send_data = []
        field = ({'name': 'note_measures', 'item': self.note_measures, 'type': 'string', 'min_len': 4, 'max_len': 128})
        item.append({'field': field})

        valid = validation(item)
        select_tab = fac_mod.SafetyMeasures.query.\
            filter(fac_mod.SafetyMeasures.note_measures == self.note_measures).count()
        if 0 < select_tab:
            valid.update({'note_measures': 'Такое примечание уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data


class ActionMeasuresInFactory(fac_mod.MeasuresInFactory):
    def get_head_name(self=fac_mod.MeasuresInFactory):
        return self.order, self.list_tab_name

    def get_data_list(self=fac_mod.MeasuresInFactory, id_factory=None):
        data = []
        count = self.query.filter_by(id_manufacture_factory=id_factory).count()
        select = self.query.order_by(self.id_safety_measures.asc()).\
            filter_by(id_manufacture_factory=id_factory).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            select_safety = fac_mod.SafetyMeasures.query.get(item.id_safety_measures)
            data.append({'id': item.id,
                         'id_safety_measures': '#' + str(item.id_safety_measures) + '#',
                         'note_measures': select_safety.note_measures})
        return self.order, data, count

    def get_to_add(self=fac_mod.MeasuresInFactory, id_master=None):
        data = []
        type_field = []
        def_drop = []
        list_tab_name = [{'id_safety_measures': 'Наименование'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field.append({'id_safety_measures': 'checkList'})
        check_list = drop.generate_check_list('MeasuresInFactory', id_master)
        data.append({'id': -1, 'id_safety_measures': ''})
        return self.order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=fac_mod.MeasuresInFactory):
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        return respon


class ActionSTDSectionInMeasures(fac_mod.STDSectionInMeasures):
    def new_records(self=fac_mod.STDSectionInMeasures):
        item = []
        field = ({'name': 'name_section', 'item': self.name_section, 'type': 'string', 'min_len': 3,
                  'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = fac_mod.STDSectionInMeasures.query.filter_by(name_section=self.name_section).count()
        if select > 0:
            valid.update({'item': 'Секция уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDThemeMeasures(fac_mod.STDThemeMeasures):
    def new_records(self=fac_mod.STDThemeMeasures):
        item = []
        field = ({'name': 'theme_measures', 'item': self.theme_measures, 'type': 'string', 'min_len': 3,
                  'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = fac_mod.STDThemeMeasures.query.filter_by(theme_measures=self.theme_measures).count()
        if select > 0:
            valid.update({'item': 'Тема мер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]
