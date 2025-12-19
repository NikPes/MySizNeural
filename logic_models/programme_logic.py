from app import db
from flask_login import current_user
from sqlalchemy import and_

import models.programme_learning_models as prog_mod
import models.instruction_models as inst_mod
import logic_models.instruction_logic as inst_log
import models.working_models as work_mod
import models.division_models as div_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionProgramme(prog_mod.ProgrammeLearning):
    def get_head_name(self=prog_mod.ProgrammeLearning):
        list_tab_name = [{'index_programme': 'Номер',
                          'name_programme': 'Наименование программы',
                          'id_type_programme': 'Тип',
                          'id_kind_programme': 'Вид'}]
        return self.order, list_tab_name

    def get_data_list(self=prog_mod.ProgrammeLearning, id_subj=None):
        order = ['id',
                 'index_programme',
                 'name_programme',
                 'id_type_programme',
                 'id_kind_programme']
        data = []
        count = self.query.\
            filter(prog_mod.ProgrammeLearning.id_subject == id_subj).count()
        select = self.query.\
            filter(prog_mod.ProgrammeLearning.id_subject == id_subj).\
            join(prog_mod.STDTypeProgramme).\
            order_by(prog_mod.STDTypeProgramme.type_programme.desc(), prog_mod.ProgrammeLearning.index_programme.asc()).\
            limit(self.in_page).\
            offset(self.page * self.in_page).all()
        for item in select:
            if prog_mod.STDTypeProgramme.query.filter_by(id=item.id_type_programme).first():
                type_programme = prog_mod.STDTypeProgramme.query.filter_by(id=item.id_type_programme).first()
                show_type = type_programme.type_programme
            else:
                show_type = None
            if prog_mod.STDKindProgramme.query.filter_by(id=item.id_kind_programme).first():
                kind_programme = prog_mod.STDKindProgramme.query.filter_by(id=item.id_kind_programme).first()
                show_kind = kind_programme.kind_programme
            else:
                show_kind = None
            data.append({'id': item.id,
                         'index_programme': item.index_programme,
                         'name_programme': item.name_programme,
                         'id_type_programme': show_type,
                         'id_kind_programme': show_kind})
        return data, order, count

    def get_to_add(self=prog_mod.ProgrammeLearning):
        order = ['id', 'index_programme', 'name_programme',
                 'id_type_programme', 'id_kind_programme']
        drop_field = []
        def_drop = []
        check_list = []
        list_tab_name = [{'index_programme': 'Номер программы',
                          'name_programme': 'Наименование программы',
                          'id_type_programme': 'Тип программы',
                          'id_kind_programme': 'Вид программы'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'index_programme': 'intField',
                       'name_programme': 'inputField',
                       'id_type_programme': 'dropField',
                       'id_kind_programme': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('ProgrammeLearning')
        data = [{'id': -1,
                 'index_programme': '',
                 'name_programme': '',
                 'id_type_programme': '',
                 'id_kind_programme': ''}]
        return order, data, list_tab_name, type_field, check_list, drop_field, def_drop

    def new_records(self=prog_mod.ProgrammeLearning):
        item = []
        respon = []
        field = ({'name': 'name_programme', 'item': self.name_programme, 'type': 'string', 'min_len': 3,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_edit(self=prog_mod.ProgrammeLearning, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        order = ['id', 'index_programme', 'name_programme',
                 'id_type_programme', 'id_kind_programme']
        data = []
        list_tab_name = []
        type_field = []
        drop_field = []
        def_drop = []
        list_tab_name.append({'index_programme': 'Номер программы',
                              'name_programme': 'Наименование программы',
                              'id_type_programme': 'Тип программы',
                              'id_kind_programme': 'Вид программы'})
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field.append({'index_programme': 'intField',
                           'name_programme': 'inputField',
                           'id_type_programme': 'dropField',
                           'id_kind_programme': 'dropField'})
        drop_field, def_drop = drop.generate_drop('ProgrammeLearning')
        data.append({'id': select.id,
                     'index_programme': select.index_programme,
                     'name_programme': select.name_programme,
                     'id_type_programme': ActionSTDTypeProgramme.get_type(id_item=select.id_type_programme),
                     'id_kind_programme': ActionSTDKindProgramme.get_type(id_item=select.id_kind_programme)})
        return order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=prog_mod.ProgrammeLearning):
        item = []
        respon = []
        field = ({'name': 'name_programme', 'item': self.name_programme, 'type': 'string', 'min_len': 1,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        select = prog_mod.ProgrammeLearning.query.\
            filter(and_(prog_mod.ProgrammeLearning.name_programme == self.name_programme,
                        prog_mod.ProgrammeLearning.access_status == current_user.access_user)).count()
        if select > 1:
            valid.update({'name_programme': 'Программа с таким наименованием уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


# class ActionInstructionInProgramme(prog_mod.InstructionInProgramme):
#     def get_head_name(self=prog_mod.InstructionInProgramme):
#         list_tab_name = [{'id_instruction': 'Инструкция',
#                           'time_in_lesson': 'Время',
#                           'change_time': 'Автовремя'}]
#         return self.order, list_tab_name
#
#     def get_data_list(self=prog_mod.InstructionInProgramme, id_programme=None):
#         order = ['id',
#                  'id_instruction',
#                  'time_in_lesson',
#                  'change_time']
#         data = []
#         count = 0
#         if id_programme:
#             count = self.query. \
#                 filter_by(id_programme=id_programme).count()
#             select = self.query. \
#                 filter(self.id_programme == id_programme). \
#                 join(inst_mod.InstructionWPD). \
#                 order_by(inst_mod.InstructionWPD.id_theme_instruction.asc()). \
#                 limit(self.in_page). \
#                 offset(self.page * self.in_page). \
#                 all()
#             for item in select:
#                 instruction_wpd = inst_mod.InstructionWPD.query.filter_by(id=item.id_instruction).first()
#                 data.append({'id': item.id,
#                              'id_instruction': str(inst_log.ActionSTDThemeInstWPD.
#                                                    get_index(id_item=instruction_wpd.id_theme_instruction)) + ' (' +
#                                                instruction_wpd.index_instruction + ') ' +
#                                                instruction_wpd.name_instruction,
#                              'time_in_lesson': item.time_in_lesson,
#                              'change_time': 'Да' if item.change_time else 'Нет'})
#         return data, order, count
#
#     def get_to_add(self=prog_mod.InstructionInProgramme, id_master=None):
#         order = ['id', 'id_instruction']
#         data = []
#         list_tab_name = []
#         type_field = []
#         def_drop = []
#         list_tab_name.append({'id_instruction': 'Наименование'})
#         # type of field: inputField, checkList, dropField, dateField
#         type_field.append({'id_instruction': 'checkList'})
#         check_list = drop.generate_check_list('inst_wpd_in_prog', id_master)
#         data.append({'id': -1,
#                      'id_instruction': ''})
#         return order, data, list_tab_name, type_field, check_list, def_drop
#
#     def valid(self=prog_mod.InstructionInProgramme):
#         valid = {}
#         valid.update({'valid': True})
#         return [{'valid': valid}]
#
#     def get_to_edit(self=prog_mod.InstructionInProgramme, id_edit=None):
#         select = self.query.filter_by(id=id_edit).first()
#         order = ['id', 'time_in_lesson', 'change_time', 'all_programme', 'type_programme_edit']
#         data = []
#         list_tab_name = []
#         type_field = []
#         drop_field = []
#         def_drop = []
#         list_tab_name.append({'time_in_lesson': 'Время на инструкцию',
#                               'change_time': 'Автокорректировка времени',
#                               'all_programme': 'Массовое изменение?',
#                               'type_programme_edit': 'Тип программ для изменения?'})
#         # type of field: inputField, checkList, dropField, dateField, floatField
#         type_field.append({'time_in_lesson': 'intField',
#                            'change_time': 'dropField',
#                            'all_programme': 'dropField',
#                            'type_programme_edit': 'dropField'})
#         drop_field, def_drop = drop.generate_drop('edit_time_instruction')
#         data.append({'id': select.id,
#                      'time_in_lesson': select.time_in_lesson,
#                      'change_time': 'Да' if select.change_time else 'Нет',
#                      'all_programme': 'Нет',
#                      'type_programme_edit': 'Всем'})
#         return order, data, list_tab_name, type_field, drop_field, def_drop
#
#     def edit_record(self=prog_mod.InstructionInProgramme):
#         item = []
#         respon = []
#         valid = {}
#         valid.update({'valid': True})
#         respon.append({'valid': valid})
#         if valid['valid'] is True:
#             db.session.commit()
#         respon.append({'valid': valid})
#         return respon


class ActionThemeInProgramme(prog_mod.ThemeInProgramme):
    def get_head_name(self=prog_mod.ThemeInProgramme):
        list_tab_name = [{'id_std_theme_inst_wpd': 'Тема обучения',
                          'time_in_theme': 'Часы'}]
        return self.order, list_tab_name

    def get_data_list(self=prog_mod.ThemeInProgramme, id_programme_learning=None):
        order = ['id',
                 'id_std_theme_inst_wpd',
                 'time_in_theme']
        data = []
        count = self.query.filter_by(id_programme_learning=id_programme_learning).count()
        select_theme = self.query.filter_by(id_programme_learning=id_programme_learning).\
            join(inst_mod.STDThemeInstWPD, inst_mod.STDThemeInstWPD.id == self.id_std_theme_inst_wpd).\
            order_by(inst_mod.STDThemeInstWPD.index_theme).\
            all()
        for item in select_theme:
            item_theme = inst_mod.STDThemeInstWPD.query.get(item.id_std_theme_inst_wpd)
            data.append({'id': item.id,
                         'id_std_theme_inst_wpd': item_theme.theme_instruction,
                         'time_in_theme': item.time_in_theme})
        return data, order, count

    def get_to_add(self=prog_mod.ThemeInProgramme, id_master=None):
        def_drop = []
        list_tab_name = [{'id_std_theme_inst_wpd': 'Тема обучения'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_std_theme_inst_wpd': 'checkList'}]
        check_list = drop.generate_check_list('ThemeInProgramme', id_master)
        data = [{'id': -1,
                 'id_std_theme_inst_wpd': ''}]
        return self.order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=prog_mod.ThemeInProgramme):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]

    def get_to_edit(self=prog_mod.ThemeInProgramme, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        order = ['id', 'time_in_theme']
        drop_field = []
        def_drop = []
        list_tab_name = [{'time_in_theme': 'Время'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'time_in_theme': 'floatField'}]
        data = [{'id': select.id,
                 'time_in_theme': select.time_in_theme}]
        return order, data, list_tab_name, type_field, drop_field, def_drop


class ActionTimeInstructionInTheme(prog_mod.TimeInstructionInTheme):
    def get_head_name(self=prog_mod.TimeInstructionInTheme):
        list_tab_name = [{'id_instruction': 'Инструкция',
                          'time_in_lesson': 'Минуты',
                          'change_time': 'Автокорректировка времени'}]
        return self.order, list_tab_name

    def get_data_list(self=prog_mod.TimeInstructionInTheme, id_master=None):
        order = ['id',
                 'id_instruction',
                 'time_in_lesson',
                 'change_time']
        data = []
        count = self.query.filter_by(id_theme_in_programme=id_master).count()
        select_time_instruction_in_theme = self.query.filter_by(id_theme_in_programme=id_master).\
            join(inst_mod.InstructionWPD, inst_mod.InstructionWPD.id == self.id_instruction).\
            order_by(inst_mod.InstructionWPD.index_instruction).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select_time_instruction_in_theme:
            item_instruction = inst_mod.InstructionWPD.query.get(item.id_instruction)
            data.append({'id': item.id,
                         'id_instruction': '(' + item_instruction.index_instruction + ') ' +
                                           item_instruction.name_instruction,
                         'time_in_lesson': item.time_in_lesson,
                         'change_time': item.change_time})
        return data, order, count

    def get_to_edit(self=prog_mod.TimeInstructionInTheme, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        order = ['id', 'time_in_lesson', 'change_time']
        data = []
        list_tab_name = []
        type_field = []
        drop_field = []
        def_drop = []
        list_tab_name.append({'time_in_lesson': 'Время на инструкцию',
                              'change_time': 'Автокорректировка времени'})
        # type of field: inputField, checkList, dropField, dateField, floatField
        type_field.append({'time_in_lesson': 'floatField',
                           'change_time': 'dropField'})
        drop_field, def_drop = drop.generate_drop('edit_time_instruction')
        data.append({'id': select.id,
                     'time_in_lesson': select.time_in_lesson,
                     'change_time': 2 if select.change_time else 1})
        return order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=prog_mod.TimeInstructionInTheme):
        item = []
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionListPositionInProgramme(prog_mod.ListPositionInProgramme):
    def get_head_name(self=prog_mod.ListPositionInProgramme):
        list_tab_name = [{'id_div_position': 'Отношение к профессиям'}]
        return self.order, list_tab_name,

    def get_data_list(self=prog_mod.ListPositionInProgramme, id_programme_learning=None):
        order = ['id',
                 'id_div_position']
        data = []
        count = self.query.filter_by(id_programme_learning=id_programme_learning).count()
        select_div_position = self.query.\
            filter_by(id_programme_learning=id_programme_learning). \
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select_div_position:
            item_div_pos = div_mod.DivPosition.query.filter_by(id=item.id_div_position).first()
            item_div = div_mod.Division.query.filter_by(id=item_div_pos.id_division).first()
            item_pos = div_mod.AllPosition.query.filter_by(id=item_div_pos.id_position).first()
            data.append({'id': item.id,
                         'id_div_position': item_pos.position + ' (' + item_div.division + ')'})
        return data, order, count

    def get_to_add(self=prog_mod.ListPositionInProgramme, id_master=-1):
        order = ['id', 'id_div_position']
        def_drop = []
        list_tab_name = [{'id_div_position': 'Отношение к профессиям'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_div_position': 'checkList'}]
        check_list = drop.generate_check_list('ListPositionInProgramme', id_master)
        data = [{'id': -1,
                 'id_div_position': ''}]
        return order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=prog_mod.ListPositionInProgramme):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]


class ActionMemberCommissionProgramme(prog_mod.MemberCommissionProgramme):
    def get_head_name(self=prog_mod.MemberCommissionProgramme):
        list_tab_name = [{'id_member': 'ФИО',
                          'id_role': 'Роль'}]
        return self.order, list_tab_name,

    def get_data_list(self=prog_mod.MemberCommissionProgramme, id_programme_learning=None):
        order = ['id',
                 'id_member',
                 'id_role']
        data = []
        count = self.query.\
            order_by(prog_mod.MemberCommissionProgramme.id_role.asc()).\
            filter_by(id_programme_learning=id_programme_learning).count()
        select = self.query.\
            order_by(prog_mod.MemberCommissionProgramme.id_role.asc()).\
            filter_by(id_programme_learning=id_programme_learning).\
            limit(self.in_page).\
            offset(self.page * self.in_page).all()
        for item in select:
            if work_mod.Working.query.filter_by(id=item.id_member).first():
                member = work_mod.Working.query.filter_by(id=item.id_member).first()
                member_show = member.fio
            else:
                member_show = 'Удален'
            if prog_mod.STDRoleCommissionProgramme.query.filter_by(id=item.id_role).first():
                role = prog_mod.STDRoleCommissionProgramme.query.filter_by(id=item.id_role).first()
                show_role = role.name_role
            else:
                show_role = None
            data.append({'id': item.id,
                         'id_member': member_show,
                         'id_role': show_role})
        return data, order, count

    def get_to_add(self=prog_mod.MemberCommissionProgramme, id_master=-1):
        order = ['id', 'id_member']
        def_drop = []
        list_tab_name = [{'id_member': 'ФИО'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_member': 'checkList'}]
        check_list = drop.generate_check_list('MemberCommissionProgramme', id_master)
        data = [{'id': -1,
                 'id_member': ''}]
        return order, data, list_tab_name, type_field, check_list, def_drop

    def get_to_edit(self=prog_mod.MemberCommissionProgramme, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        order = ['id', 'id_role']
        drop_field = []
        def_drop = []
        list_tab_name = [{'id_role': 'Роль работника'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'id_role': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('MemberCommissionProgramme')
        if prog_mod.STDRoleCommissionProgramme.query.filter_by(id=select.id_role).first():
            role_show = prog_mod.STDRoleCommissionProgramme.query.filter_by(id=select.id_role).first()
            role_show = role_show.name_role
        else:
            role_show = None
        data = [{'id': select.id,
                 'id_role': role_show}]
        return order, data, list_tab_name, type_field, drop_field, def_drop

    def valid(self=prog_mod.MemberCommissionProgramme):
        item = []
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


# def action_move_instruction():
#
#     select_programme = prog_mod.ProgrammeLearning.query.all()
#
#     for item_prog in select_programme:
#         select_instruction = prog_mod.InstructionInThemeProgramme.query.\
#             join(prog_mod.ThemeProgrammeLearning).\
#             filter(prog_mod.ThemeProgrammeLearning.id_programme_learning == item_prog.id).\
#             filter(prog_mod.InstructionInThemeProgramme.id_theme_programme == prog_mod.ThemeProgrammeLearning.id).all()
#
#         for item_instr in select_instruction:
#             instruction = prog_mod.InstructionInProgramme(id_instruction=item_instr.id_instruction,
#                                                           id_programme=item_prog.id,
#                                                           time_in_lesson=item_instr.time_in_lesson,
#                                                           change_time=item_instr.change_time)
#             db.session.add(instruction)
#     db.session.commit()


class ActionSTDTypeProgramme(prog_mod.STDTypeProgramme):
    def get_type(self=prog_mod.STDTypeProgramme, id_item=None):
        types = ''
        if id_item:
            std_type = self.query.filter_by(id=id_item).first()
            if std_type:
                types = std_type.type_programme
        return types

    def get_id_type(self=prog_mod.STDTypeProgramme, name=None):
        id_type = None
        if name:
            std_type = self.query.filter_by(type_programme=name).first()
            if std_type:
                id_type = std_type.id
        return id_type

    def add_std_type_prog(self=prog_mod.STDTypeProgramme):
        item = []
        respon = []
        field = ({'name': 'type_programme', 'item': self.type_programme, 'type': 'string', 'min_len': 1,
                  'max_len': 12})
        item.append({'field': field})
        valid = validation(item)
        select = prog_mod.STDTypeProgramme.query.filter_by(type_programme=self.type_programme).count()
        if select > 0:
            valid.update({'type_programme': 'Данный тип программ уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDKindProgramme(prog_mod.STDKindProgramme):
    def get_type(self=prog_mod.STDKindProgramme, id_item=None):
        types = ''
        if id_item:
            std_kind = self.query.filter_by(id=id_item).first()
            if std_kind:
                types = std_kind.kind_programme
        return types

    def get_id_kind(self=prog_mod.STDKindProgramme, name=None):
        id_kind = None
        if name:
            std_kind = self.query.filter_by(kind_programme=name).first()
            if std_kind:
                id_kind = std_kind.id
        return id_kind

    def add_std_kind_prog(self=prog_mod.STDKindProgramme):
        item = []
        respon = []
        field = ({'name': 'kind_programme', 'item': self.kind_programme, 'type': 'string', 'min_len': 1,
                  'max_len': 12})
        item.append({'field': field})
        valid = validation(item)
        select = prog_mod.STDKindProgramme.query.filter_by(kind_programme=self.kind_programme).count()
        if select > 0:
            valid.update({'kind_programme': 'Данный вид программ уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDRoleCommissionProgramme(prog_mod.STDRoleCommissionProgramme):
    def get_type(self=prog_mod.STDRoleCommissionProgramme, id_item=None):
        types = ''
        if id_item:
            std_role = self.query.filter_by(id=id_item).first()
            if std_role:
                types = std_role.name_role
        return types

    def add_std_role_comm_prog(self=prog_mod.STDRoleCommissionProgramme):
        item = []
        respon = []
        field = ({'name': 'name_role', 'item': self.name_role, 'type': 'string', 'min_len': 1,
                  'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = prog_mod.STDRoleCommissionProgramme.query.filter_by(name_role=self.name_role).count()
        if select > 0:
            valid.update({'name_role': 'Данная роль в согласовании программ уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
