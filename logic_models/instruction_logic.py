from app import db
import datetime
from flask_login import current_user
from sqlalchemy import or_, and_

import models.instruction_models as inst_mod
import logic_models.instruction_theme_logic as inst_theme_log
import models.working_models as work_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionInstructionWPD(inst_mod.InstructionWPD):
    def get_head_name(self=inst_mod.InstructionWPD):
        list_tab_name = [{'index_instruction': 'Номер',
                          'name_instruction': 'Наименование инструкции',
                          'date_confirmation': 'Утверждена',
                          'id_type_instruction': 'Вид',
                          'id_theme_instruction': 'Тема'}]
        return self.order, list_tab_name

    def get_data_list(self=inst_mod.InstructionWPD):
        data = []
        iotv = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='ИОТВ').first()
        iotp = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='ИОТП').first()
        count = self.query. \
            filter(or_(self.id_type_instruction == iotv.id, self.id_type_instruction == iotp.id)).count()
        type_no_show = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='Внешние').first()
        select = self.query. \
            order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
            filter(inst_mod.InstructionWPD.id_type_instruction != type_no_show.id). \
            limit(self.in_page). \
            offset(self.page * self.in_page).all()
        for item in select:
            if inst_mod.STDTypeInstWPD.query.filter_by(id=item.id_type_instruction).first():
                type_instruction = inst_mod.STDTypeInstWPD.query.filter_by(id=item.id_type_instruction).first()
                show_type = type_instruction.type_instruction_wpd
            else:
                show_type = 'None'
            if inst_mod.STDThemeInstWPD.query.filter_by(id=item.id_theme_instruction).first():
                theme_instruction = inst_mod.STDThemeInstWPD.query.filter_by(id=item.id_theme_instruction).first()
                show_theme = theme_instruction.theme_instruction
            else:
                show_theme = 'None'
            if item.date_confirmation:
                date_confirmation = datetime.datetime.strptime(str(item.date_confirmation), '%Y-%m-%d').date()
                date_confirmation_to_show = date_confirmation.strftime("%d.%m.%Y")
            else:
                date_confirmation_to_show = item.date_confirmation
            data.append({'id': item.id,
                         'index_instruction': item.index_instruction,
                         'name_instruction': item.name_instruction,
                         'date_confirmation': date_confirmation_to_show,
                         'id_type_instruction': show_type,
                         'id_theme_instruction': show_theme})
        return self.order, data, count

    def get_to_add(self=inst_mod.InstructionWPD):
        list_tab_name = [{'index_instruction': 'Номер инструкции',
                          'name_instruction': 'Наименование инструкции',
                          'date_confirmation': 'Дата утверждения',
                          'id_type_instruction': 'Вид инструкции',
                          'id_theme_instruction': 'Тема'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'index_instruction': 'inputField',
                       'name_instruction': 'inputField',
                       'date_confirmation': 'dateField',
                       'id_type_instruction': 'dropField',
                       'id_theme_instruction': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='InstructionWPD')
        data = [{'id': -1,
                 'index_instruction': '',
                 'name_instruction': '',
                 'date_confirmation': '',
                 'id_type_instruction': '',
                 'id_theme_instruction': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def add_instruction(self=inst_mod.InstructionWPD):
        item = []
        respon = []
        field = ({'name': 'index_instruction', 'item': self.index_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 256})
        item.append({'field': field})
        field = ({'name': 'name_instruction', 'item': self.name_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.InstructionWPD.query.filter_by(index_instruction=self.index_instruction).count()
        if select > 1:
            valid.update({'siz_name': 'Инструкция с таким номером уже существует'})
            valid.update({'valid': False})
        select = inst_mod.InstructionWPD.query.filter_by(name_instruction=self.name_instruction).count()
        if select > 1:
            valid.update({'siz_name': 'Инструкция с таким наименованием уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_edit(self=inst_mod.InstructionWPD, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        list_tab_name = [{'index_instruction': 'Номер инструкции',
                          'name_instruction': 'Наименование инструкции',
                          'date_confirmation': 'Дата утверждения',
                          'id_type_instruction': 'Вид инструкции',
                          'id_theme_instruction': 'Тема'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'index_instruction': 'inputField',
                       'name_instruction': 'inputField',
                       'date_confirmation': 'dateField',
                       'id_type_instruction': 'dropField',
                       'id_theme_instruction': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('InstructionWPD', id_edit)
        data = [{'id': select.id,
                 'index_instruction': select.index_instruction,
                 'name_instruction': select.name_instruction,
                 'date_confirmation': select.date_confirmation,
                 'id_type_instruction': ActionSTDTypeInstWPD.get_type(id_item=select.id_type_instruction),
                 'id_theme_instruction': inst_theme_log.ActionInstructionTheme.get_theme(id_item=select.id_theme_instruction)}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=inst_mod.InstructionWPD):
        item = []
        field = ({'name': 'index_instruction', 'item': self.index_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 120})
        item.append({'field': field})
        field = ({'name': 'name_instruction', 'item': self.name_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.InstructionWPD.query.filter_by(index_instruction=self.index_instruction).count()
        if select > 1:
            valid.update({'index_instruction': 'Инструкция с таким номером уже существует'})
            valid.update({'valid': False})
        select = inst_mod.InstructionWPD.query.filter_by(name_instruction=self.name_instruction).count()
        if select > 1:
            valid.update({'name_instruction': 'Инструкция с таким наименованием уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionQuestionInstruction(inst_mod.QuestionInstruction):
    def get_head_name(self=inst_mod.QuestionInstruction):
        list_tab_name = [{'question': 'Наименование вопроса'}]
        return self.order, list_tab_name

    def get_data_list(self=inst_mod.QuestionInstruction, id_instruction=None):
        data = []
        count = 0
        if id_instruction:
            count = self.query. \
                filter_by(id_instruction=id_instruction).count()
            select = self.query. \
                filter_by(id_instruction=id_instruction). \
                order_by(self.question.asc()). \
                limit(self.in_page). \
                offset(self.page * self.in_page). \
                all()
            for item in select:
                data.append({'id': item.id,
                             'question': item.question})
        return self.order, data, count

    def get_to_add(self=inst_mod.QuestionInstruction):
        drop_field = []
        def_drop = []
        list_tab_name = [{'question': 'Вопрос: '}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'question': 'inputField'}]
        data = [{'id': -1,
                 'question': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def add_question(self=inst_mod.QuestionInstruction):
        item = []
        field = ({'name': 'question', 'item': self.question, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.QuestionInstruction.query. \
            filter(and_(inst_mod.QuestionInstruction.question == self.question,
                        inst_mod.QuestionInstruction.id_instruction == self.id_instruction)).count()
        if select > 0:
            valid.update({'question': 'Такой вопрос в данной инструкции уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=inst_mod.QuestionInstruction, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        drop_field = []
        def_drop = []
        list_tab_name = [{'question': 'Вопрос к инструкции'}]
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field = [{'question': 'inputField'}]
        data = [{'id': select.id,
                 'question': select.question}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=inst_mod.QuestionInstruction):
        item = []
        field = ({'name': 'question', 'item': self.question, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.QuestionInstruction.query. \
            filter_by(question=self.question).all()
        for item in select:
            if item.id != self.id and item.id_instruction == self.id_instruction:
                valid.update({'neural_key_word': 'Такой вопрос в данной инструкции уже есть'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionInstructionNTD(inst_mod.InstructionWPD):
    def get_head_name(self=inst_mod.InstructionWPD):
        list_tab_name = [{'index_instruction': 'Обозначение',
                          'name_instruction': 'Наименование нормативного документа',
                          'id_theme_instruction': 'Тема'}]
        return self.order, list_tab_name

    def get_data_list(self=inst_mod.InstructionWPD):
        data = []
        type_show = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd='Внешние').first()
        count = self.query. \
            order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
            filter_by(id_type_instruction=type_show.id).count()
        select = self.query. \
            order_by(inst_mod.InstructionWPD.index_instruction.asc()). \
            filter_by(id_type_instruction=type_show.id). \
            limit(self.in_page). \
            offset(self.page * self.in_page).all()
        for item in select:
            if inst_mod.STDThemeInstWPD.query.filter_by(id=item.id_theme_instruction).first():
                theme_instruction = inst_mod.STDThemeInstWPD.query.filter_by(id=item.id_theme_instruction).first()
                show_theme = theme_instruction.theme_instruction
            else:
                show_theme = 'None'
            data.append({'id': item.id,
                         'index_instruction': item.index_instruction,
                         'name_instruction': item.name_instruction,
                         'id_theme_instruction': show_theme})
        return self.order, data, count

    def get_to_add(self=inst_mod.InstructionWPD):
        drop_field = []
        def_drop = []
        list_tab_name = [{'index_instruction': 'Обозначение нормативного документа',
                          'name_instruction': 'Наименование нормативного документа',
                          'id_theme_instruction': 'Тема'}]
        # type of field: inputField, checkList, dropField, dateField
        drop_field, def_drop = drop.generate_drop(table_name='InstructionWPD')
        type_field = [{'index_instruction': 'inputField',
                       'name_instruction': 'inputField',
                       'id_theme_instruction': 'dropField'}]
        data = [{'id': -1,
                 'index_instruction': '',
                 'name_instruction': '',
                 'id_theme_instruction': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def add_instruction(self=inst_mod.InstructionWPD):
        item = []
        field = ({'name': 'index_instruction', 'item': self.index_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 256})
        item.append({'field': field})
        field = ({'name': 'name_instruction', 'item': self.name_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.InstructionWPD.query. \
            filter(and_(inst_mod.InstructionWPD.index_instruction == self.index_instruction,
                        inst_mod.InstructionWPD.name_instruction == self.name_instruction)).count()
        if select > 0:
            valid.update({'index_instruction': 'Документ с таким обозначением  и наименованием уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=inst_mod.InstructionWPD, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        drop_field = []
        def_drop = []
        list_tab_name = [{'index_instruction': 'Номер инструкции',
                          'name_instruction': 'Наименование инструкции',
                          'id_theme_instruction': 'Тема'}]
        # type of field: inputField, checkList, dropField, dateField, floatField
        drop_field, def_drop = drop.generate_drop(table_name='InstructionWPD', id_edit=id_edit)
        type_field = [{'index_instruction': 'inputField',
                       'name_instruction': 'inputField',
                       'id_theme_instruction': 'dropField'}]
        data = [{'id': select.id,
                 'index_instruction': select.index_instruction,
                 'name_instruction': select.name_instruction,
                 'id_theme_instruction': inst_theme_log.ActionInstructionTheme.get_theme(id_item=select.id_theme_instruction)}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop


class ActionSTDTypeInstWPD(inst_mod.STDTypeInstWPD):
    def get_type(self=inst_mod.STDTypeInstWPD, id_item=None):
        types = ''
        if id_item:
            std_type = self.query.filter_by(id=id_item).first()
            if std_type:
                types = std_type.type_instruction_wpd
        return types

    def add_stdtype_inst(self=inst_mod.STDTypeInstWPD):
        item = []
        respon = []
        field = ({'name': 'type_instruction_wpd', 'item': self.type_instruction_wpd, 'type': 'string', 'min_len': 1,
                  'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.STDTypeInstWPD.query.filter_by(type_instruction_wpd=self.type_instruction_wpd).count()
        if select > 0:
            valid.update({'item': 'Данный тип инструкций уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionMemberInstructionCommission(inst_mod.MemberInstructionCommission):
    def get_head_name(self=inst_mod.MemberInstructionCommission):
        list_tab_name = [{'id_working': 'ФИО',
                          'id_std_role': 'Действие'}]
        return self.order, list_tab_name

    def get_data_list(self=inst_mod.MemberInstructionCommission):
        data = []
        list_member = inst_mod.MemberInstructionCommission.query. \
            filter_by(access_status=current_user.access_user). \
            limit(self.in_page). \
            offset(self.page * self.in_page).all()
        count = self.query.filter_by(access_status=current_user.access_user).count()
        for item in list_member:
            working = work_mod.Working.query.filter_by(id=item.id_working).first()
            role = inst_mod.STDRoleListInstruction.query.filter_by(id=item.id_std_role).first()
            data.append({'id': item.id,
                         'id_working': working.fio,
                         'id_std_role': role.role_list_instruction})
        return self.order, data, count

    def get_to_add(self=inst_mod.MemberInstructionCommission):
        list_tab_name = [{'id_working': 'Работник',
                          'id_std_role': 'Действие'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_working': 'dropField',
                       'id_std_role': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='RoleListInstruction')
        data = [{'id': -1,
                 'id_working': '',
                 'id_std_role': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def new_records(self=inst_mod.MemberInstructionCommission):
        valid = {}
        valid.update({'valid': True})
        select = inst_mod.MemberInstructionCommission.query. \
            filter(and_(inst_mod.MemberInstructionCommission.access_status == current_user.access_user,
                        inst_mod.MemberInstructionCommission.id_std_role == self.id_std_role)).count()
        if select > 0:
            valid.update({'id_std_role': 'Роль уже назначена'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=inst_mod.MemberInstructionCommission, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()

        list_tab_name = [{'id_working': 'Работник',
                          'id_std_role': 'Действие'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_working': 'dropField',
                       'id_std_role': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='RoleListInstruction')

        data = [{'id': -1,
                 'id_working': select.id_working,
                 'id_std_role': select.id_std_role}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=inst_mod.MemberInstructionCommission):
        item = []
        valid = {'valid': True}
        select = inst_mod.MemberInstructionCommission.query.\
            filter(and_(inst_mod.MemberInstructionCommission.id_working == self.id_working,
                        inst_mod.MemberInstructionCommission.access_status == current_user.access_user)).count()
        if select > 1:
            valid.update({'id_working': 'Работник уже назначен'})
            valid.update({'valid': False})
        select = inst_mod.MemberInstructionCommission.query.\
            filter(and_(inst_mod.MemberInstructionCommission.id_std_role == self.id_std_role,
                        inst_mod.MemberInstructionCommission.access_status == current_user.access_user)).count()
        if select > 1:
            valid.update({'id_std_role': 'Роль уже занята'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDRoleListInstruction(inst_mod.STDRoleListInstruction):
    def get_role(self=inst_mod.STDRoleListInstruction, id_item=None):
        role = ''
        if self.query.filter_by(id=id_item).first():
            std_type = self.query.filter_by(id=id_item).first()
            if std_type:
                role = std_type.role_list_instruction
        return role

    def add_std_role(self=inst_mod.STDRoleListInstruction):
        item = []
        field = ({'name': 'role_list_instruction', 'item': self.role_list_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 12})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.STDRoleListInstruction.query. \
            filter_by(role_list_instruction=self.role_list_instruction).count()
        if select > 0:
            valid.update({'item': 'Данная роль уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDThemeInstWPD(inst_mod.STDThemeInstWPD):
    def get_index(self=inst_mod.STDThemeInstWPD, id_item=None):
        types = ''
        if id_item:
            std_theme = self.query.filter_by(id=id_item).first()
            if std_theme:
                types = std_theme.index_theme
        return types
