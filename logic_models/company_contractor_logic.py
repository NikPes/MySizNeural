from app import db
import datetime
from flask_login import current_user
from sqlalchemy import and_

import models.company_contractor_models as com_mod
import models.division_models as div_mod
import logic_models.working_logic as work_log
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionCompanyContractor(com_mod.CompanyContractor):
    def get_head_name(self=com_mod.CompanyContractor):
        if current_user.status_user == 'user':
            order = ['id', 'name_company', 'store_note']
        else:
            order = ['id', 'name_company', 'store_note', 'access_status']
        return order, self.list_tab_name

    def get_data_list(self=com_mod.CompanyContractor):
        data = []
        if current_user.status_user == 'user':
            count = self.query.filter_by(access_status=current_user.access_user).count()
            select = self.query.order_by(com_mod.CompanyContractor.name_company.asc()). \
                filter_by(access_status=current_user.access_user). \
                limit(self.in_page). \
                offset(self.page * self.in_page). \
                all()
            order = ['id', 'name_company', 'store_note']
        else:
            count = self.query.count()
            select = self.query.order_by(com_mod.CompanyContractor.name_company.asc()). \
                limit(self.in_page). \
                offset(self.page * self.in_page). \
                all()
            order = self.order

        for item in select:
            data.append({'id': item.id,
                         'name_company': item.name_company,
                         'store_note': item.store_note,
                         'access_status': item.access_status})
        return order, data, count

    def get_to_add(self=com_mod.CompanyContractor):
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'name_company': 'inputField',
                       'store_note': 'inputField',
                       'access_status': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('CompanyContractor')
        data = [{'id': -1,
                 'name_company': '',
                 'store_note': '',
                 'access_status': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=com_mod.CompanyContractor):
        item = []
        send_data = []
        field = ({'name': 'name_company', 'item': self.name_company, 'type': 'string', 'min_len': 4, 'max_len': 128})
        item.append({'field': field})
        field = ({'name': 'store_note', 'item': self.store_note, 'type': 'string', 'min_len': 4, 'max_len': 128})
        item.append({'field': field})

        valid = validation(item)
        select_tab = com_mod.CompanyContractor.query.\
            filter(and_(com_mod.CompanyContractor.name_company == self.name_company,
                        com_mod.CompanyContractor.store_note == self.store_note)).count()
        if 0 < select_tab:
            valid.update({'name_company': 'Наименование фирмы для таких работ уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data

    def get_to_edit(self=com_mod.CompanyContractor, id_edit=None):
        data = []
        drop_field = []
        def_drop = []
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'name_company': 'inputField',
                       'store_note': 'inputField',
                       'access_status': 'dropField'}]
        if self.query.get(id_edit):
            select_company = self.query.get(id_edit)
            drop_field, def_drop = drop.generate_drop('CompanyContractor')
            data = [{'id': -1,
                     'name_company': select_company.name_company,
                     'store_note': select_company.store_note,
                     'access_status': select_company.access_status}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=com_mod.CompanyContractor):
        item = []
        send_data = []
        field = ({'name': 'name_company', 'item': self.name_company, 'type': 'string', 'min_len': 4, 'max_len': 128})
        item.append({'field': field})
        field = ({'name': 'store_note', 'item': self.store_note, 'type': 'string', 'min_len': 4, 'max_len': 128})
        item.append({'field': field})

        valid = validation(item)
        select_tab = com_mod.CompanyContractor.query.\
            filter(and_(com_mod.CompanyContractor.name_company == self.name_company,
                        com_mod.CompanyContractor.store_note == self.store_note)).count()
        if 1 < select_tab:
            valid.update({'name_company': 'Наименование компании с таким описанием уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data


class ActionWorkingCompany(com_mod.WorkingCompany):
    def get_head_name(self=com_mod.WorkingCompany):
        order = ['id', 'fio', 'dob', 'id_position', 'id_functional', 'id_rating', 'id_electric', 'date_briefing']
        return order, self.list_tab_name

    def get_data_list(self=com_mod.WorkingCompany, id_company=None):
        data = []
        count = self.query.filter_by(id_company=id_company).count()
        select = self.query.filter_by(id_company=id_company).limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            show_position = None
            if item.date_briefing:
                date_briefing = datetime.datetime.strptime(str(item.date_briefing), '%Y-%m-%d').date()
                date_briefing_to_show = date_briefing.strftime("%d.%m.%Y")
            else:
                date_briefing_to_show = item.date_briefing
            if com_mod.AllPositionCompany.query.filter_by(id=item.id_position).first():
                select_position = com_mod.AllPositionCompany.query.filter_by(id=item.id_position).first()
                show_position = select_position.position
            if com_mod.STDFunctional.query.get(item.id_functional):
                select_functional = com_mod.STDFunctional.query.get(item.id_functional)
                select_functional_show = select_functional.functional
            else:
                select_functional_show = 'не назначено'
            data.append({'id': item.id,
                         'fio': item.fio,
                         'dob': item.dob,
                         'id_position': show_position,
                         'id_functional': select_functional_show,
                         'date_briefing': date_briefing_to_show,
                         'id_electric': work_log.ActionSTDElectric.get_electric(id_item=item.id_electric),
                         'id_rating': work_log.ActionSTDRating.get_rating(id_item=item.id_rating)})
        return self.order, data, count

    def get_to_add(self=com_mod.WorkingCompany, id_master=None):
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'id_company': 'dropField',
                       'fio': 'inputField',
                       'dob': 'intField',
                       'date_briefing': 'dateField',
                       'id_position': 'dropField',
                       'id_functional': 'dropField',
                       'id_electric': 'dropField',
                       'id_rating': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('WorkingCompany')
        select_company = com_mod.CompanyContractor.query.get(id_master)
        data = [{'id': -1,
                 'id_company': select_company.name_company + ' (' + select_company.store_note + ')',
                 'fio': '',
                 'dob': '',
                 'date_briefing': '',
                 'id_position': '',
                 'id_functional': '',
                 'id_electric': '',
                 'id_rating': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=com_mod.WorkingCompany):
        item = []
        send_data = []
        field = ({'name': 'fio', 'item': self.fio, 'type': 'string', 'min_len': 4, 'max_len': 100})
        item.append({'field': field})

        valid = validation(item)
        select_tab = com_mod.WorkingCompany.query.\
            filter(and_(com_mod.WorkingCompany.fio == self.fio,
                        com_mod.WorkingCompany.id_company == self.id_company,
                        com_mod.WorkingCompany.dob == self.dob)).count()
        if 0 < select_tab:
            valid.update({'fio': 'Работник в данной фирме уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data

    def get_to_edit(self=com_mod.WorkingCompany, id_edit=None):
        data = []
        drop_field = []
        def_drop = []
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'id_company': 'dropField',
                       'fio': 'inputField',
                       'dob': 'intField',
                       'date_briefing': 'dateField',
                       'id_position': 'dropField',
                       'id_functional': 'dropField',
                       'id_electric': 'dropField',
                       'id_rating': 'dropField'}]
        if self.query.get(id_edit):
            select_working = self.query.get(id_edit)
            drop_field, def_drop = drop.generate_drop('WorkingCompany')
            select_company = com_mod.CompanyContractor.query.get(select_working.id_company)
            if com_mod.AllPositionCompany.query.get(select_working.id_position):
                select_position = com_mod.AllPositionCompany.query.get(select_working.id_position)
                select_position_show = select_position.position
            else:
                select_position_show = 'не назначено'
            if work_log.ActionSTDElectric.get_electric(id_item=select_working.id_electric):
                select_electric_show = work_log.ActionSTDElectric.get_electric(id_item=select_working.id_electric)
            else:
                select_electric_show = 'не назначено'
            if work_log.ActionSTDRating.get_rating(id_item=select_working.id_rating):
                select_rating_show = work_log.ActionSTDRating.get_rating(id_item=select_working.id_rating)
            else:
                select_rating_show = 'не назначено'
            if com_mod.STDFunctional.query.get(select_working.id_functional):
                select_functional = com_mod.STDFunctional.query.get(select_working.id_functional)
                select_functional_show = select_functional.functional
            else:
                select_functional_show = 'не назначено'
            if select_working.date_briefing:
                briefing = select_working.date_briefing.strftime("%Y-%m-%d")
            else:
                briefing = datetime.datetime.now().strftime("%Y-%m-%d")
            data = [{'id': -1,
                     'id_company': select_company.name_company + ' (' + select_company.store_note + ')',
                     'fio': select_working.fio,
                     'dob': select_working.dob,
                     'date_briefing': briefing,
                     'id_position': select_position_show,
                     'id_functional': select_functional_show,
                     'id_electric': select_electric_show,
                     'id_rating': select_rating_show}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=com_mod.WorkingCompany):
        item = []
        send_data = []
        field = ({'name': 'fio', 'item': self.fio, 'type': 'string', 'min_len': 4, 'max_len': 100})
        item.append({'field': field})

        valid = validation(item)
        select_tab = com_mod.WorkingCompany.query.\
            filter(and_(com_mod.WorkingCompany.fio == self.fio,
                        com_mod.WorkingCompany.id_company == self.id_company,
                        com_mod.WorkingCompany.dob == self.dob)).count()
        if 1 < select_tab:
            valid.update({'fio': 'Работник уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data


class ActionAllPositionCompany(com_mod.AllPositionCompany):
    def get_head_name(self=com_mod.AllPositionCompany):
        return self.order, self.list_tab_name

    def get_data_list(self=com_mod.AllPositionCompany):
        data = []
        count = self.query.count()
        select = self.query.limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            print(item.id_meaning_pos)
            select_position = div_mod.STDMeaningPos.query.get(item.id_meaning_pos)
            data.append({'id': item.id,
                         'position': item.position,
                         'id_meaning_pos': select_position.meaning})
        return self.order, data, count

    def get_to_add(self=com_mod.AllPositionCompany):
        # type of field: inputField, checkList, dropField, dateField
        drop_field, def_drop = drop.generate_drop('position_company')
        type_field = [{'position': 'inputField',
                       'id_meaning_pos': 'dropField'}]
        data = [{'id': -1,
                 'position': '',
                 'id_meaning_pos': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=com_mod.AllPositionCompany):
        item = []
        send_data = []
        field = ({'name': 'position', 'item': self.position, 'type': 'string', 'min_len': 4, 'max_len': 100})
        item.append({'field': field})

        valid = validation(item)
        select_tab = com_mod.AllPositionCompany.query.\
            filter(com_mod.AllPositionCompany.position == self.position).count()
        if 0 < select_tab:
            valid.update({'position': 'Должность/профессия уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data

    def get_to_edit(self=com_mod.AllPositionCompany, id_edit=None):
        data = []
        drop_field = []
        def_drop = []
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        drop_field, def_drop = drop.generate_drop('position_company')
        type_field = [{'position': 'inputField',
                       'id_meaning_pos': 'dropField'}]
        if self.query.get(id_edit):
            select_position = self.query.get(id_edit)
            if div_mod.STDMeaningPos.query.get(select_position.id_meaning_pos):
                select_meaning_pos = div_mod.STDMeaningPos.query.get(select_position.id_meaning_pos)
                meaning_pos_show = select_meaning_pos.meaning
            else:
                meaning_pos_show = ''
            data = [{'id': -1,
                     'position': select_position.position,
                     'id_meaning_pos': meaning_pos_show}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=com_mod.AllPositionCompany):
        item = []
        send_data = []
        field = ({'name': 'position', 'item': self.position, 'type': 'string', 'min_len': 4, 'max_len': 100})
        item.append({'field': field})

        valid = validation(item)
        select_tab = com_mod.AllPositionCompany.query.\
            filter(com_mod.AllPositionCompany.position == self.position).count()
        if 1 < select_tab:
            valid.update({'position': 'Такая должность уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        send_data.append({'valid': valid})
        return send_data


class ActionSTDFunctional(com_mod.STDFunctional):
    def new_records(self=com_mod.STDFunctional):
        item = []
        field = ({'name': 'functional', 'item': self.functional, 'type': 'string', 'min_len': 3, 'max_len': 60})
        item.append({'field': field})
        valid = validation(item)
        select = com_mod.STDFunctional.query.filter_by(functional=self.functional).count()
        if select > 0:
            valid.update({'functional': 'Функция для работника уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]
