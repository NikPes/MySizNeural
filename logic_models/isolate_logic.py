from app import db
import datetime
from flask_login import current_user

import models.isolate_models as iso_mod
import models.division_models as div_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionIsolate(iso_mod.Isolate):
    def get_head_name(self=iso_mod.Isolate):
        list_tab_name = [{'name_isolate': 'Наименование',
                          'begin_date': 'Поступление',
                          'inventory_number': 'Инв. №',
                          'inspection_date': 'Дата осмотра',
                          'inspection_period': 'Период осмотра',
                          'hose_pressure': 'Давление исп.',
                          'carrying_capacity': 'Масса исп.',
                          'test_date': 'Дата исп.',
                          'test_period': 'Период исп.'}]
        return self.order, list_tab_name

    def get_data_list(self=iso_mod.Isolate, id_div=None):
        data = []
        count = self.query.filter_by(id_div_isolate=id_div).count()
        select = self.query.order_by(iso_mod.Isolate.inventory_number.asc()).\
            filter_by(id_div_isolate=id_div).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            if item.inspection_date:
                inspection_date = datetime.datetime.strptime(str(item.inspection_date), '%Y-%m-%d').date()
                inspection_date_to_show = inspection_date.strftime("%d.%m.%Y")
            else:
                inspection_date_to_show = item.inspection_date
            if item.test_date:
                test_date = datetime.datetime.strptime(str(item.test_date), '%Y-%m-%d').date()
                test_date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                test_date_to_show = item.test_date
            if item.begin_date:
                begin_date = datetime.datetime.strptime(str(item.begin_date), '%Y-%m-%d').date()
                begin_date_to_show = begin_date.strftime("%d.%m.%Y")
            else:
                begin_date_to_show = item.test_date
            data.append({'id': item.id,
                         'name_isolate': item.name_isolate,
                         'begin_date': begin_date_to_show,
                         'inventory_number': item.inventory_number,
                         'inspection_date': inspection_date_to_show,
                         'inspection_period': item.inspection_period,
                         'hose_pressure': item.hose_pressure,
                         'carrying_capacity': item.carrying_capacity,
                         'test_date': test_date_to_show,
                         'test_period': item.test_period})
        return self.order, data, count

    def get_to_add(self=iso_mod.Isolate, id_master=None):
        drop_field = []
        def_drop = []
        drop_field, def_drop = drop.generate_drop(table_name='isolate_add', id_edit=id_master)
        div = ''
        if id_master != -1 and id_master:
            id_div_isolate = div_mod.Division.query.filter_by(id=int(id_master)).first()
            div = id_div_isolate.division
        data = [{'id': -1,
                 'id_div_isolate': div,
                 'name_isolate': '',
                 'begin_date': '',
                 'inventory_number': '',
                 'inspection_date': '',
                 'inspection_period': '3',
                 'hose_pressure': '13',
                 'carrying_capacity': '200',
                 'test_date': '',
                 'test_period': '6'}]
        return self.order, data, self.list_tab_name, self.type_field, drop_field, def_drop

    def add_records(self=iso_mod.Isolate):
        item = []
        respon = []
        field = ({'name': 'name_isolate', 'item': self.name_isolate, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'inventory_number', 'item': self.inventory_number, 'type': 'string', 'min_len': 2,
                  'max_len': 32})
        item.append({'field': field})

        valid = validation(item)
        if self.inventory_number:
            select_tab = iso_mod.Isolate.query.filter(iso_mod.Isolate.inventory_number == self.inventory_number).count()
            if 0 < select_tab:
                valid.update({'inventory_number': 'Инвентарный № занят'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_edit(self=iso_mod.Isolate, id_edit=None):

        select_isolate = iso_mod.Isolate.query.filter_by(id=int(id_edit)).first()
        id_div_isolate = div_mod.Division.query.filter_by(id=select_isolate.id_div_isolate).first()
        div = id_div_isolate.division

        if select_isolate.inspection_date:
            inspection_date = datetime.datetime.strptime(str(select_isolate.inspection_date), '%Y-%m-%d').date()
            inspection_date_to_show = inspection_date.strftime('%Y-%m-%d')
        else:
            inspection_date_to_show = select_isolate.inspection_date

        if select_isolate.test_date:
            test_date = datetime.datetime.strptime(str(select_isolate.test_date), '%Y-%m-%d').date()
            test_date_to_show = test_date.strftime('%Y-%m-%d')
        else:
            test_date_to_show = select_isolate.test_date

        if select_isolate.begin_date:
            begin_date = datetime.datetime.strptime(str(select_isolate.begin_date), '%Y-%m-%d').date()
            begin_date_to_show = begin_date.strftime('%Y-%m-%d')
        else:
            begin_date_to_show = select_isolate.begin_date

        drop_field, def_drop = drop.generate_drop(table_name='isolate_edit', id_edit=int(id_edit))

        data = [{'id': select_isolate.id,
                 'id_div_isolate': div,
                 'name_isolate': select_isolate.name_isolate,
                 'begin_date': begin_date_to_show,
                 'inventory_number': select_isolate.inventory_number,
                 'inspection_date': inspection_date_to_show,
                 'inspection_period': select_isolate.inspection_period,
                 'test_date': test_date_to_show,
                 'hose_pressure': select_isolate.hose_pressure,
                 'carrying_capacity': select_isolate.carrying_capacity,
                 'test_period': select_isolate.test_period}]
        return self.order, data, self.list_tab_name, self.type_field, drop_field, def_drop

    def edit_records(self=iso_mod.Isolate):
        item = []
        respon = []
        field = ({'name': 'name_isolate', 'item': self.name_isolate, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'inventory_number', 'item': self.inventory_number, 'type': 'string', 'min_len': 2, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        if self.inventory_number:
            select_tab = iso_mod.Isolate.query.filter_by(inventory_number=self.inventory_number).count()
            if 1 < select_tab:
                valid.update({'inventory_number': 'Инвентарный № занят'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionJournalIsolate(iso_mod.JournalIsolate):
    def get_head_name(self=iso_mod.JournalIsolate):
        list_tab_name = [{'division': 'Относится к службе',
                          'name_isolate': 'Наименование',
                          'inventory_number': 'Инв. №',
                          'inspection_date': 'Дата осмотра',
                          'result_inspection': 'Результат осмотра',
                          'next_inspection_date': 'След. осмотр',
                          'hose_pressure': 'Давление исп.',
                          'result_hose_pressure': 'Результат герметич.',
                          'carrying_capacity': 'Масса исп.',
                          'test_date': 'Дата исп.',
                          'result_test_rope': 'Результат веревка',
                          'result_test_belt': 'Результат пояс',
                          'next_test_date': 'След. исп.'}]

        return self.order, list_tab_name

    def get_data_list(self=iso_mod.JournalIsolate):
        data = []
        order = ['id',
                 'division',
                 'name_isolate',
                 'inventory_number',
                 'inspection_date',
                 'result_inspection',
                 'next_inspection_date',
                 'hose_pressure',
                 'result_hose_pressure',
                 'carrying_capacity',
                 'test_date',
                 'result_test_belt',
                 'result_test_rope',
                 'next_test_date',
                 'access_status']
        # order_by(self.inspection_date.asc()). \
        count = self.query.\
            order_by(self.id.asc()).\
            order_by(self.inspection_date.asc()).\
            filter_by(access_status=current_user.access_user).\
            count()
        select = self.query.\
            filter_by(access_status=current_user.access_user).\
            order_by(self.id.asc()).\
            order_by(self.inspection_date.asc()).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()

        for item in select:
            if item.inspection_date:
                test_date = datetime.datetime.strptime(str(item.inspection_date), '%Y-%m-%d').date()
                inspection_date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                inspection_date_to_show = item.inspection_date
            if item.next_inspection_date:
                next_inspection_date = datetime.datetime.strptime(str(item.next_inspection_date), '%Y-%m-%d').date()
                next_inspection_date_to_show = next_inspection_date.strftime("%d.%m.%Y")
            else:
                next_inspection_date_to_show = item.test_date
            if item.test_date:
                test_date = datetime.datetime.strptime(str(item.test_date), '%Y-%m-%d').date()
                test_date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                test_date_to_show = item.next_test_date
            if item.next_test_date:
                next_test_date = datetime.datetime.strptime(str(item.next_test_date), '%Y-%m-%d').date()
                next_test_date_to_show = next_test_date.strftime("%d.%m.%Y")
            else:
                next_test_date_to_show = item.next_test_date
            data.append({'id': item.id,
                         'division': item.division,
                         'name_isolate': item.name_isolate,
                         'inventory_number': item.inventory_number,
                         'inspection_date': inspection_date_to_show,
                         'result_inspection': item.result_inspection,
                         'next_inspection_date': next_inspection_date_to_show,
                         'hose_pressure': item.hose_pressure,
                         'result_hose_pressure': item.result_hose_pressure,
                         'carrying_capacity': item.carrying_capacity,
                         'test_date': test_date_to_show,
                         'result_test_rope': item.result_test_rope,
                         'result_test_belt': item.result_test_belt,
                         'next_test_date': next_test_date_to_show})
        return order, data, count

    def get_to_add(self=iso_mod.JournalIsolate):
        order = ['type_test',
                 'test_date',
                 'result_inspection',
                 'result_hose_pressure',
                 'result_test_rope',
                 'result_test_belt',
                 'name_isolate']
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'type_test': 'dropField',
                       'test_date': 'dateField',
                       'result_inspection': 'dropField',
                       'result_hose_pressure': 'dropField',
                       'result_test_belt': 'dropField',
                       'result_test_rope': 'dropField',
                       'name_isolate': 'checkList'}]
        check_list = drop.generate_check_list('isolate')
        drop_field, def_drop = drop.generate_drop('journal_isolate')
        result_isolate = iso_mod.STDResultIsolate.query.filter_by(result_isolate='Удовл.').first()
        data = [{'id': -1,
                 'type_test': 'Осмотр',
                 'test_date': '',
                 'result_inspection': result_isolate.result_isolate,
                 'result_hose_pressure': result_isolate.result_isolate,
                 'result_test_belt': result_isolate.result_isolate,
                 'result_test_rope': result_isolate.result_isolate,
                 'name_isolate': ''}]
        def_drop = ({'result_inspection': result_isolate.result_isolate,
                     'result_hose_pressure': result_isolate.result_isolate,
                     'result_test_belt': result_isolate.result_isolate,
                     'result_test_rope': result_isolate.result_isolate})
        return order, data, self.list_tab_name, type_field, check_list, drop_field, def_drop

    def add_records(self=iso_mod.JournalIsolate):
        item = []
        result = []
        field = ({'name': 'inspection_date', 'item': self.inspection_date, 'type': 'dateField', 'min_len': 8,
                  'max_len': 100})
        item.append({'field': field})
        valid = validation(item)
        # valid.update({'valid': True})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        result.append({'valid': valid})
        return result

    def get_to_edit(self=iso_mod.JournalIsolate, id_edit=None):
        drop_field = []
        def_drop = []

        select_journal_isolate = iso_mod.JournalIsolate.query.filter_by(id=int(id_edit)).first()

        if select_journal_isolate.inspection_date:
            inspection_date = datetime.datetime.strptime(str(select_journal_isolate.inspection_date), '%Y-%m-%d').date()
            inspection_date_to_show = inspection_date.strftime('%Y-%m-%d')
        else:
            inspection_date_to_show = select_journal_isolate.inspection_date

        if select_journal_isolate.next_inspection_date:
            next_inspection_date = datetime.datetime.strptime(str(select_journal_isolate.next_inspection_date),
                                                              '%Y-%m-%d').date()
            next_inspection_date_to_show = next_inspection_date.strftime('%Y-%m-%d')
        else:
            next_inspection_date_to_show = select_journal_isolate.next_inspection_date

        if select_journal_isolate.test_date:
            test_date = datetime.datetime.strptime(str(select_journal_isolate.test_date), '%Y-%m-%d').date()
            test_date_to_show = test_date.strftime('%Y-%m-%d')
        else:
            test_date_to_show = select_journal_isolate.test_date

        if select_journal_isolate.next_test_date:
            next_test_date = datetime.datetime.strptime(str(select_journal_isolate.next_test_date), '%Y-%m-%d').date()
            next_test_date_to_show = next_test_date.strftime('%Y-%m-%d')
        else:
            next_test_date_to_show = select_journal_isolate.next_test_date

        if select_journal_isolate.begin_date:
            begin_date = datetime.datetime.strptime(str(select_journal_isolate.begin_date), '%Y-%m-%d').date()
            begin_date_to_show = begin_date.strftime('%Y-%m-%d')
        else:
            begin_date_to_show = select_journal_isolate.begin_date

        # drop_field, def_drop = drop.generate_drop(table_name='journal_isolate_edit', id_edit=int(id_edit))
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'division': 'inputField',
                       'begin_date': 'dateField',
                       'name_isolate': 'inputField',
                       'inventory_number': 'inputField',
                       'hose_pressure': 'intField',
                       'result_hose_pressure': 'inputField',
                       'carrying_capacity': 'intField',
                       'inspection_date': 'dateField',
                       'result_inspection': 'inputField',
                       'next_inspection_date': 'dateField',
                       'test_date': 'dateField',
                       'result_test_rope': 'inputField',
                       'result_test_belt': 'inputField',
                       'next_test_date': 'dateField'}]

        data = [{'id': select_journal_isolate.id,
                 'begin_date': begin_date_to_show,
                 'division': select_journal_isolate.division,
                 'name_isolate': select_journal_isolate.name_isolate,
                 'inventory_number': select_journal_isolate.inventory_number,
                 'hose_pressure': select_journal_isolate.hose_pressure,
                 'result_hose_pressure': select_journal_isolate.result_hose_pressure,
                 'carrying_capacity': select_journal_isolate.carrying_capacity,
                 'inspection_date': inspection_date_to_show,
                 'result_inspection': select_journal_isolate.result_inspection,
                 'next_inspection_date': next_inspection_date_to_show,
                 'test_date': test_date_to_show,
                 'result_test_rope': select_journal_isolate.result_test_rope,
                 'result_test_belt': select_journal_isolate.result_test_belt,
                 'next_test_date': next_test_date_to_show}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=iso_mod.JournalIsolate):
        item = []
        respon = []
        field = ({'name': 'name_isolate', 'item': self.name_isolate, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'inventory_number', 'item': self.inventory_number, 'type': 'string', 'min_len': 2, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDResultIsolate(iso_mod.STDResultIsolate):
    def add_result_isolate(self=iso_mod.STDResultIsolate):
        item = []
        respon = []
        field = ({'name': 'result_isolate', 'item': self.result_isolate, 'type': 'string', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = iso_mod.STDResultIsolate.query.filter_by(result_isolate=self.result_isolate).count()
        if select > 0:
            valid.update({'item': 'Результат испытания уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
