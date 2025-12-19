from app import db
from flask_login import current_user
from sqlalchemy import or_, and_

import models.programme_learning_models as prog_mod
import models.instruction_models as inst_mod
import logic_models.instruction_logic as inst_log
import models.working_models as work_mod
import models.division_models as div_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionProgrammeLearningCfgInstructionWPD(inst_mod.InstructionWPD):
    def get_head_name(self=inst_mod.InstructionWPD):
        list_tab_name = [{'index_instruction': 'Номер',
                          'name_instruction': 'Наименование инструкции',
                          'id_type_instruction': 'Вид'}]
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
            data.append({'id': item.id,
                         'index_instruction': item.index_instruction,
                         'name_instruction': item.name_instruction,
                         'id_type_instruction': show_type})
        return self.order, data, count


class ActionInstructionWPDForDivPos(prog_mod.InstructionForDivPos):
    def get_head_name(self=prog_mod.InstructionForDivPos):
        list_tab_name = [{'id_div_position': 'Профессии'}]
        return self.order, list_tab_name

    def get_data_list(self=prog_mod.InstructionForDivPos, id_instruction=None):
        data = []
        count = self.query.\
            filter(and_(self.id_instruction == id_instruction, self.access_status == current_user.access_user)).count()
        select_div_position = self.query.\
            filter(and_(self.id_instruction == id_instruction, self.access_status == current_user.access_user)).\
            join(div_mod.DivPosition, div_mod.DivPosition.id == self.id_div_position). \
            join(div_mod.AllPosition, div_mod.AllPosition.id == div_mod.DivPosition.id_position). \
            order_by(div_mod.AllPosition.position.asc()). \
            limit(self.in_page). \
            offset(self.page * self.in_page). \
            all()
        for item in select_div_position:
            item_div_pos = div_mod.DivPosition.query.filter_by(id=item.id_div_position).first()
            item_div = div_mod.Division.query.filter_by(id=item_div_pos.id_division).first()
            item_pos = div_mod.AllPosition.query.filter_by(id=item_div_pos.id_position).first()
            data.append({'id': item.id,
                         'id_div_position': item_pos.position + ' (' + item_div.division + ')'})
        return self.order, data, count

    def get_to_add(self=prog_mod.InstructionForDivPos, id_instruction=None):
        order = ['id', 'id_div_position']
        data = []
        list_tab_name = []
        type_field = []
        def_drop = []
        list_tab_name.append({'id_div_position': 'Профессии'})
        # type of field: inputField, checkList, dropField, dateField
        type_field.append({'id_div_position': 'checkList'})
        check_list = drop.generate_check_list('inst_for_div', id_instruction)
        data.append({'id': -1,
                     'id_div_position': ''})
        return order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=prog_mod.InstructionForDivPos):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]


class ActionProgrammeLearningCfgInstructionNTD(inst_mod.InstructionWPD):
    def get_head_name(self=inst_mod.InstructionWPD):
        list_tab_name = [{'index_instruction': 'Обозначение',
                          'name_instruction': 'Наименование нормативного документа'}]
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
            data.append({'id': item.id,
                         'index_instruction': item.index_instruction,
                         'name_instruction': item.name_instruction})
        return self.order, data, count
