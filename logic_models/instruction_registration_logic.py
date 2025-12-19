from app import db
import datetime
from flask_login import current_user
from sqlalchemy import or_, and_

import models.instruction_models as inst_mod
import models.working_models as work_mod
import models.programme_learning_models as prog_mod
import models.division_models as div_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionInstructionWPD(inst_mod.InstructionWPD):
    def get_head_name(self=inst_mod.InstructionWPD):
        list_tab_name = [{'index_instruction': 'Номер',
                          'name_instruction': 'Наименование инструкции',
                          'date_confirmation': 'Утверждена'}]
        return self.order, list_tab_name

    def get_data_list(self=inst_mod.InstructionWPD):
        data = []
        select_type_inst = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='Внешние').first()
        select_instruction = self.query. \
            order_by(self.index_instruction.asc()). \
            join(prog_mod.ProgrammeLearning, prog_mod.ProgrammeLearning.access_status == current_user.access_user).\
            join(prog_mod.InstructionInProgramme,
                 prog_mod.InstructionInProgramme.id_programme == prog_mod.ProgrammeLearning.id).\
            filter(and_(self.id_type_instruction != select_type_inst.id,
                        self.id == prog_mod.InstructionInProgramme.id_instruction)). \
            distinct(self.index_instruction). \
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        count = self.query. \
            order_by(self.index_instruction.asc()). \
            join(prog_mod.ProgrammeLearning, prog_mod.ProgrammeLearning.access_status == current_user.access_user).\
            join(prog_mod.InstructionInProgramme,
                 prog_mod.InstructionInProgramme.id_programme == prog_mod.ProgrammeLearning.id).\
            filter(and_(self.id_type_instruction != select_type_inst.id,
                        self.id == prog_mod.InstructionInProgramme.id_instruction)). \
            distinct(self.index_instruction). \
            count()

        # select_instruction = self.query. \
        #     order_by(self.index_instruction.asc()). \
        #     filter(self.id_type_instruction != select_type_inst.id). \
        #     join(div_mod.Division, div_mod.Division.access_status == current_user.access_user). \
        #     join(div_mod.DivPosition, div_mod.DivPosition.id_division == div_mod.Division.id). \
        #     join(prog_mod.ListPositionInProgramme,
        #          prog_mod.ListPositionInProgramme.id_div_position == div_mod.DivPosition.id). \
        #     join(prog_mod.ThemeProgrammeLearning,
        #          prog_mod.ThemeProgrammeLearning.id_programme_learning == prog_mod.ListPositionInProgramme.
        #          id_programme_learning). \
        #     join(prog_mod.InstructionInThemeProgramme,
        #          prog_mod.InstructionInThemeProgramme.id_theme_programme == prog_mod.ThemeProgrammeLearning.id). \
        #     distinct(self.index_instruction).\
        #     filter(self.id == prog_mod.InstructionInThemeProgramme.id_instruction). \
        #     limit(self.in_page).\
        #     offset(self.page * self.in_page).\
        #     all()
        # count = self.query. \
        #     order_by(self.index_instruction.asc()). \
        #     filter(self.id_type_instruction != select_type_inst.id). \
        #     join(div_mod.Division, div_mod.Division.access_status == current_user.access_user). \
        #     join(div_mod.DivPosition, div_mod.DivPosition.id_division == div_mod.Division.id). \
        #     join(prog_mod.ListPositionInProgramme,
        #          prog_mod.ListPositionInProgramme.id_div_position == div_mod.DivPosition.id). \
        #     join(prog_mod.ThemeProgrammeLearning,
        #          prog_mod.ThemeProgrammeLearning.id_programme_learning == prog_mod.ListPositionInProgramme.
        #          id_programme_learning). \
        #     join(prog_mod.InstructionInThemeProgramme,
        #          prog_mod.InstructionInThemeProgramme.id_theme_programme == prog_mod.ThemeProgrammeLearning.id). \
        #     distinct(self.index_instruction).\
        #     filter(self.id == prog_mod.InstructionInThemeProgramme.id_instruction). \
        #     count()


        for item in select_instruction:
            if item.date_confirmation:
                date_confirmation = datetime.datetime.strptime(str(item.date_confirmation), '%Y-%m-%d').date()
                date_confirmation_to_show = date_confirmation.strftime("%d.%m.%Y")
            else:
                date_confirmation_to_show = item.date_confirmation
            data.append({'id': item.id,
                         'index_instruction': item.index_instruction,
                         'name_instruction': item.name_instruction,
                         'date_confirmation': date_confirmation_to_show})
        return self.order, data, count


class ActionJournalInstructionPWD(inst_mod.JournalInstructionPWD):
    def get_head_name(self=inst_mod.JournalInstructionPWD):
        list_tab_name = [{'date_records': 'Дата учета',
                          'name_instruction': 'Наименование инструкции',
                          'date_confirmation': 'Утверждена',
                          'index_instruction': 'Номер',
                          'date_plane_verification': 'Плановый срок проверки',
                          'accounting_person': 'Должность, ФИО проводившего учет'}]
        return self.order, list_tab_name

    def get_data_list(self=inst_mod.JournalInstructionPWD):
        data = []
        count = self.query.order_by(self.date_records.asc()).\
            filter_by(access_status=current_user.access_user).count()

        select = self.query.order_by(self.date_records.asc()).\
            filter_by(access_status=current_user.access_user).\
            limit(self.in_page).\
            offset(self.page * self.in_page).all()

        for item in select:

            if item.date_records:
                date_records = datetime.datetime.strptime(str(item.date_records), '%Y-%m-%d').date()
                date_records_to_show = date_records.strftime("%d.%m.%Y")
            else:
                date_records_to_show = item.date_records
            if item.date_confirmation:
                date_confirmation = datetime.datetime.strptime(str(item.date_confirmation), '%Y-%m-%d').date()
                date_confirmation_to_show = date_confirmation.strftime("%d.%m.%Y")
            else:
                date_confirmation_to_show = item.date_confirmation
            if item.date_plane_verification:
                date_plane_verification = datetime.datetime.strptime(str(item.date_plane_verification),
                                                                     '%Y-%m-%d').date()
                date_plane_verification_to_show = date_plane_verification.strftime("%d.%m.%Y")
            else:
                date_plane_verification_to_show = item.date_plane_verification

            data.append({'id': item.id,
                         'date_records': date_records_to_show,
                         'name_instruction': item.name_instruction,
                         'date_confirmation': date_confirmation_to_show,
                         'index_instruction': item.index_instruction,
                         'date_plane_verification': date_plane_verification_to_show,
                         'accounting_person': item.accounting_person})
        return self.order, data, count

    def get_to_add(self=inst_mod.JournalInstructionPWD):
        order = ['id', 'date_records', 'accounting_person', 'name_instruction']
        list_tab_name = [{'date_records': 'Дата внесения в журнал',
                          'accounting_person': 'Должность, ФИО проводившего учет',
                          'name_instruction': 'Наименование инструкции'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'date_records': 'dateField',
                       'accounting_person': 'dropField',
                       'name_instruction': 'checkList'}]
        check_list = drop.generate_check_list('JournalInstructionPWD')
        drop_field, def_drop = drop.generate_drop('JournalInstructionPWD')
        data = [{'id': -1,
                 'date_records': '',
                 'accounting_person': '',
                 'name_instruction': ''}]
        def_drop = []
        return order, data, list_tab_name, type_field, check_list, drop_field, def_drop

    def add_records(self=inst_mod.JournalInstructionPWD):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]
