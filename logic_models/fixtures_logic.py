from app import db
import datetime
from flask_login import current_user
from sqlalchemy import or_

import models.fixtures_models as fixt_mod
import models.division_models as div_mod
import models.subject_models as subj_mod
import models.working_models as work_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionFixtures(fixt_mod.Fixtures):
    def get_head_name(self=fixt_mod.Fixtures):
        return self.order, self.list_tab_name

    def get_data_list(self=fixt_mod.Fixtures, id_div=None):
        data = []
        count = self.query.filter_by(id_div_fixtures=id_div).count()
        select = self.query.order_by(fixt_mod.Fixtures.inventory_number.asc()).filter_by(id_div_fixtures=id_div). \
            limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            inspection = fixt_mod.STDYesNo.query.filter_by(id=item.inspection).first()
            static_test = fixt_mod.STDYesNo.query.filter_by(id=item.static_test).first()
            dynamic_test = fixt_mod.STDYesNo.query.filter_by(id=item.dynamic_test).first()
            result_test = fixt_mod.STDResultTest.query.filter_by(id=item.result_test).first()
            form_act = fixt_mod.STDFormAct.query.filter_by(id=item.form_act).first()
            if item.begin_date:
                begin_date = datetime.datetime.strptime(str(item.begin_date), '%Y-%m-%d').date()
                begin_date_to_show = begin_date.strftime("%d.%m.%Y")
            else:
                begin_date_to_show = item.test_date
            if item.test_date:
                test_date = datetime.datetime.strptime(str(item.test_date), '%Y-%m-%d').date()
                test_date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                test_date_to_show = item.test_date
            data.append({'id': item.id,
                         'fixtures': item.fixtures,
                         'inventory_number': item.inventory_number,
                         'carrying_capacity': item.carrying_capacity,
                         'production_repairs': item.production_repairs,
                         'begin_date': begin_date_to_show,
                         'inspection': inspection.yes_no if inspection else None,
                         'static_test': static_test.yes_no if static_test else None,
                         'dynamic_test': dynamic_test.yes_no if dynamic_test else None,
                         'test_date': test_date_to_show,
                         'result_test': result_test.result_test if result_test else None,
                         'periodicity_test': item.periodicity_test,
                         'form_act': form_act.name_form if form_act else None})
        return self.order, data, count

    def get_to_add(self=fixt_mod.Fixtures, id_master=None):
        drop_field = []
        def_drop = []
        order = ['id',
                 'id_div_fixtures',
                 'fixtures',
                 'inventory_number',
                 'carrying_capacity',
                 'production_repairs',
                 'begin_date',
                 'inspection',
                 'static_test',
                 'dynamic_test',
                 'test_date',
                 'result_test',
                 'periodicity_test',
                 'form_act']
        drop_field, def_drop = drop.generate_drop(table_name='fixtures_add', id_edit=id_master)
        div = ''
        if id_master != -1 and id_master:
            id_div_fixtures = div_mod.Division.query.filter_by(id=int(id_master)).first()
            div = id_div_fixtures.division
        data = [{'id': -1,
                 'id_div_fixtures': div,
                 'fixtures': '',
                 'inventory_number': '',
                 'carrying_capacity': '',
                 'production_repairs': '',
                 'begin_date': '',
                 'inspection': '',
                 'static_test': '',
                 'dynamic_test': '',
                 'test_date': '',
                 'result_test': '',
                 'periodicity_test': '',
                 'form_act': ''}]
        return order, data, self.list_tab_name, self.type_field, drop_field, def_drop

    def add_records(self=fixt_mod.Fixtures):
        item = []
        respon = []
        field = ({'name': 'fixtures', 'item': self.fixtures, 'type': 'string', 'min_len': 6, 'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'inventory_number', 'item': self.inventory_number, 'type': 'string', 'min_len': 2,
                  'max_len': 32})
        item.append({'field': field})
        field = ({'name': 'production_repairs', 'item': self.production_repairs, 'type': 'string', 'min_len': 2,
                  'max_len': 250})
        item.append({'field': field})

        valid = validation(item)
        if self.inventory_number:
            select_tab = fixt_mod.Fixtures.query.filter_by(inventory_number=self.inventory_number).count()
            if 0 < select_tab:
                valid.update({'inventory_number': 'Инвентарный № занят'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_edit(self=fixt_mod.Fixtures, id_edit=None):
        order = ['id',
                 'id_div_fixtures',
                 'fixtures',
                 'inventory_number',
                 'carrying_capacity',
                 'production_repairs',
                 'begin_date',
                 'inspection',
                 'static_test',
                 'dynamic_test',
                 'test_date',
                 'result_test',
                 'periodicity_test',
                 'form_act']
        drop_field, def_drop = drop.generate_drop(table_name='fixtures_edit', id_edit=int(id_edit))

        select_fixture = fixt_mod.Fixtures.query.filter_by(id=int(id_edit)).first()
        id_div_fixtures = div_mod.Division.query.filter_by(id=select_fixture.id_div_fixtures).first()
        div = id_div_fixtures.id

        inspection = fixt_mod.STDYesNo.query.filter_by(id=select_fixture.inspection).first()
        static_test = fixt_mod.STDYesNo.query.filter_by(id=select_fixture.static_test).first()
        dynamic_test = fixt_mod.STDYesNo.query.filter_by(id=select_fixture.dynamic_test).first()
        result_test = fixt_mod.STDResultTest.query.filter_by(id=select_fixture.result_test).first()
        if fixt_mod.STDFormAct.query.filter_by(id=select_fixture.form_act).first():
            select_form_act = fixt_mod.STDFormAct.query.filter_by(id=select_fixture.form_act).first()
            select_form_act_show = select_form_act.name_form
        else:
            select_form_act_show = None
        if select_fixture.begin_date:
            begin_date = datetime.datetime.strptime(str(select_fixture.begin_date), '%Y-%m-%d').date()
            begin_date_to_show = begin_date.strftime('%Y-%m-%d')
        else:
            begin_date_to_show = select_fixture.begin_date

        if select_fixture.test_date:
            test_date = datetime.datetime.strptime(str(select_fixture.test_date), '%Y-%m-%d').date()
            test_date_to_show = test_date.strftime('%Y-%m-%d')
        else:
            test_date_to_show = select_fixture.test_date
        data = [{'id': select_fixture.id,
                 'id_div_fixtures': div,
                 'fixtures': select_fixture.fixtures,
                 'inventory_number': select_fixture.inventory_number,
                 'carrying_capacity': select_fixture.carrying_capacity,
                 'production_repairs': select_fixture.production_repairs,
                 'begin_date': begin_date_to_show,
                 'inspection': inspection.id,
                 'static_test': static_test.id,
                 'dynamic_test': dynamic_test.id,
                 'test_date': test_date_to_show,
                 'result_test': result_test.result_test,
                 'periodicity_test': select_fixture.periodicity_test,
                 'form_act': select_form_act.id if select_form_act_show else None}]
        return order, data, self.list_tab_name, self.type_field, drop_field, def_drop

    def edit_records(self=fixt_mod.Fixtures):
        item = []
        respon = []
        field = ({'name': 'fixtures', 'item': self.fixtures, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})
        field = (
        {'name': 'id_div_fixtures', 'item': self.id_div_fixtures, 'type': 'integer', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        field = (
        {'name': 'inventory_number', 'item': self.inventory_number, 'type': 'string', 'min_len': 2, 'max_len': 32})
        item.append({'field': field})
        field = ({'name': 'production_repairs', 'item': self.production_repairs, 'type': 'string', 'min_len': 2,
                  'max_len': 250})
        item.append({'field': field})
        valid = validation(item)
        if self.inventory_number:
            select_tab = fixt_mod.Fixtures.query.filter_by(inventory_number=self.inventory_number).count()
            if 1 < select_tab:
                valid.update({'inventory_number': 'Инвентарный № занят'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionMemberCommission(fixt_mod.MemberCommissionFixture):
    def get_head_name(self=fixt_mod.MemberCommissionFixture):
        list_tab_name = [{'id_member': 'ФИО',
                          'id_role': 'Роль',
                          'order_commission': 'приказ'}]
        return self.order, list_tab_name

    def get_data_list(self=fixt_mod.MemberCommissionFixture):
        data = []
        count = 0
        access = current_user.access_user
        select = self.query. \
            join(subj_mod.Subject, or_(subj_mod.Subject.access_status == access,
                                       subj_mod.Subject.access_status == 'all')). \
            join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_subject == subj_mod.Subject.id).\
            join(div_mod.Division, div_mod.Division.id == subj_mod.SubjectDiv.id_division).\
            join(work_mod.Working, work_mod.Working.id_division == div_mod.Division.id).\
            filter(self.id_member == work_mod.Working.id).\
            all()

        for item in select:
            count += 1
            member = work_mod.Working.query.filter_by(id=item.id_member).first()
            role = fixt_mod.STDRoleCommissionFixture.query.filter_by(id=item.id_role).first()
            data.append({'id': item.id,
                         'id_member': member.fio,
                         'id_role': role.std_role,
                         'order_commission': item.order_commission})
        return self.order, data, count

    def get_to_add(self=fixt_mod.MemberCommissionFixture):
        order = ['id', 'order_commission', 'id_member', 'id_role']
        list_tab_name = [{'order_commission': 'Приказ о назначении комиссии',
                          'id_member': 'Председатель комиссии',
                          'id_role': 'члены комиссии'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'order_commission': 'inputField',
                       'id_member': 'dropField',
                       'id_role': 'checkList'}]
        check_list = drop.generate_check_list('MemberCommissionFixture')
        drop_field, def_drop = drop.generate_drop('MemberCommissionFixture')
        data = [{'id': -1,
                 'order_commission': '',
                 'id_member': '',
                 'id_role': ''}]
        return order, data, list_tab_name, type_field, check_list, drop_field, def_drop

    def add_member_comission(self=fixt_mod.MemberCommissionFixture):
        item = []
        respon = []
        field = ({'name': 'order_commission', 'item': self.order_commission, 'type': 'string', 'min_len': 3,
                  'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionJournalFixtures(fixt_mod.JournalFixtures):
    def get_head_name(self=fixt_mod.JournalFixtures):
        return self.order, self.list_tab_name

    def get_data_list(self=fixt_mod.JournalFixtures):
        data = []
        count = self.query.\
            order_by(self.id.asc()). \
            order_by(self.test_date.asc()). \
            filter_by(access_status=current_user.access_user).\
            count()
        select = self.query.\
            order_by(self.id.asc()). \
            order_by(self.test_date.asc()). \
            filter_by(access_status=current_user.access_user).\
            limit(self.in_page). \
            offset(self.page * self.in_page).\
            all()

        for item in select:
            if item.previous_test_date:
                test_date = datetime.datetime.strptime(str(item.previous_test_date), '%Y-%m-%d').date()
                prev_date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                prev_date_to_show = item.previous_test_date
            if item.test_date:
                test_date = datetime.datetime.strptime(str(item.test_date), '%Y-%m-%d').date()
                item_date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                item_date_to_show = item.test_date
            if item.next_test_date:
                test_date = datetime.datetime.strptime(str(item.next_test_date), '%Y-%m-%d').date()
                next_date_to_show = test_date.strftime("%d.%m.%Y")
            else:
                next_date_to_show = item.next_test_date

            result_test = fixt_mod.STDResultTest.query.filter_by(id=item.result_test).first()

            data.append({'id': item.id,
                         'division': item.division,
                         'fixtures': item.fixtures,
                         'inventory_number': item.inventory_number,
                         'carrying_capacity': item.carrying_capacity,
                         'previous_test_date': prev_date_to_show,
                         'test_reason': item.test_reason,
                         'production_repairs': item.production_repairs,
                         'inspection': item.inspection,
                         'static_test': item.static_test,
                         'dynamic_test': item.dynamic_test,
                         'test_date': item_date_to_show,
                         'result_test': result_test.result_test if result_test else None,
                         'next_test_date': next_date_to_show,
                         'form_act': item.form_act})
        return self.order, data, count

    def get_to_add(self=fixt_mod.JournalFixtures):
        order = ['test_date',
                 'test_reason',
                 'result_test',
                 'fixtures']
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'test_date': 'dateField',
                       'test_reason': 'dropField',
                       'result_test': 'dropField',
                       'fixtures': 'checkList'}]
        check_list = drop.generate_check_list('fixtures')
        drop_field, def_drop = drop.generate_drop('journal_fixtures')
        reason = fixt_mod.STDTestReason.query.filter_by(reason='периодическое').first()
        data = [{'id': -1,
                 'test_date': '',
                 'test_reason': reason.reason,
                 'result_test': '',
                 'fixtures': ''}]
        def_drop = ({'test_reason': reason.reason})
        return order, data, self.list_tab_name, type_field, check_list, drop_field, def_drop

    def add_records(self=fixt_mod.JournalFixtures):
        item = []
        result = []
        field = ({'name': 'test_date', 'item': self.test_date, 'type': 'dateField', 'min_len': 8,
                  'max_len': 100})
        item.append({'field': field})
        valid = validation(item)
        # valid.update({'valid': True})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        result.append({'valid': valid})
        return result

    def get_to_edit(self=fixt_mod.JournalFixtures, id_edit=None):
        drop_field = []
        def_drop = []
        drop_field, def_drop = drop.generate_drop(table_name='journal_fixtures', id_edit=int(id_edit))

        select_journal = fixt_mod.JournalFixtures.query.filter_by(id=int(id_edit)).first()
        if select_journal.test_date:
            test_date = datetime.datetime.strptime(str(select_journal.test_date), '%Y-%m-%d').date()
            test_date_to_show = test_date.strftime('%Y-%m-%d')
        else:
            test_date_to_show = select_journal.test_date
        if select_journal.previous_test_date:
            previous_test_date = datetime.datetime.strptime(str(select_journal.previous_test_date), '%Y-%m-%d').date()
            previous_test_date_to_show = previous_test_date.strftime('%Y-%m-%d')
        else:
            previous_test_date_to_show = select_journal.previous_test_date
        if select_journal.next_test_date:
            next_test_date = datetime.datetime.strptime(str(select_journal.next_test_date), '%Y-%m-%d').date()
            next_test_date_to_show = next_test_date.strftime('%Y-%m-%d')
        else:
            next_test_date_to_show = select_journal.next_test_date
        result_test = fixt_mod.STDResultTest.query.filter_by(id=select_journal.result_test).first()
        select_form_act = fixt_mod.STDFormAct.query.filter_by(id=select_journal.form_act).first()
        data = [{'id': select_journal.id,
                 'division': select_journal.division,
                 'fixtures': select_journal.fixtures,
                 'inventory_number': select_journal.inventory_number,
                 'carrying_capacity': select_journal.carrying_capacity,
                 'previous_test_date': previous_test_date_to_show,
                 'test_reason': select_journal.test_reason,
                 'production_repairs': select_journal.production_repairs,
                 'inspection': select_journal.inspection,
                 'static_test': select_journal.static_test,
                 'dynamic_test': select_journal.dynamic_test,
                 'test_date': test_date_to_show,
                 'result_test': result_test.result_test,
                 'next_test_date': next_test_date_to_show,
                 'form_act': select_form_act.name_form}]
        return self.order, data, self.list_tab_name, self.type_field, drop_field, def_drop

    def edit_records(self=fixt_mod.JournalFixtures):
        item = []
        respon = []
        field = ({'name': 'division', 'item': self.fixtures, 'type': 'string', 'min_len': 4, 'max_len': 150})
        item.append({'field': field})
        field = ({'name': 'fixtures', 'item': self.fixtures, 'type': 'string', 'min_len': 4, 'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'inventory_number', 'item': self.inventory_number, 'type': 'string', 'min_len': 2,
                  'max_len': 32})
        item.append({'field': field})
        field = ({'name': 'test_reason', 'item': self.test_reason, 'type': 'string', 'min_len': 4, 'max_len': 24})
        item.append({'field': field})
        field = ({'name': 'production_repairs', 'item': self.production_repairs, 'type': 'string', 'min_len': 2,
                  'max_len': 250})
        item.append({'field': field})
        field = ({'name': 'inspection', 'item': self.inspection, 'type': 'string', 'min_len': 2, 'max_len': 8})
        item.append({'field': field})
        field = ({'name': 'static_test', 'item': self.static_test, 'type': 'string', 'min_len': 2, 'max_len': 8})
        item.append({'field': field})
        field = ({'name': 'dynamic_test', 'item': self.dynamic_test, 'type': 'string', 'min_len': 2, 'max_len': 8})
        item.append({'field': field})

        valid = validation(item)
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDTestReason(fixt_mod.STDTestReason):
    def add_std_reason(self=fixt_mod.STDTestReason):
        item = []
        respon = []
        field = ({'name': 'reason', 'item': self.reason, 'type': 'string', 'min_len': 1, 'max_len': 24})
        item.append({'field': field})
        valid = validation(item)
        select = fixt_mod.STDTestReason.query.filter_by(reason=self.reason).count()
        if select > 0:
            valid.update({'item': 'Причина испытания уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionFormAct(fixt_mod.STDFormAct):
    def add_std_form(self=fixt_mod.STDFormAct):
        item = []
        respon = []
        field = ({'name': 'name_form', 'item': self.name_form, 'type': 'string', 'min_len': 3, 'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = fixt_mod.STDFormAct.query.filter_by(name_form=self.name_form).count()
        if select > 0:
            valid.update({'item': 'Форма уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDRole(fixt_mod.STDRoleCommissionFixture):
    def add_std_role(self=fixt_mod.STDRoleCommissionFixture):
        item = []
        respon = []
        field = ({'name': 'std_role', 'item': self.std_role, 'type': 'string', 'min_len': 3, 'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = fixt_mod.STDRoleCommissionFixture.query.filter_by(std_role=self.std_role).count()
        if select > 0:
            valid.update({'item': 'Роль уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDYesNo(fixt_mod.STDYesNo):
    def add_std_yes_no(self=fixt_mod.STDYesNo):
        item = []
        respon = []
        field = ({'name': 'yes_no', 'item': self.yes_no, 'type': 'string', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = fixt_mod.STDYesNo.query.filter_by(yes_no=self.yes_no).count()
        if select > 0:
            valid.update({'item': 'Да/Нет уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDResultTest(fixt_mod.STDResultTest):
    def add_std_result(self=fixt_mod.STDResultTest):
        item = []
        respon = []
        field = ({'name': 'result_test', 'item': self.result_test, 'type': 'string', 'min_len': 1, 'max_len': 64})
        item.append({'field': field})
        valid = validation(item)
        select = fixt_mod.STDResultTest.query.filter_by(result_test=self.result_test).count()
        if select > 0:
            valid.update({'item': 'Результат уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
