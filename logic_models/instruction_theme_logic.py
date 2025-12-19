from app import db
import datetime
from flask_login import current_user
from sqlalchemy import or_

import models.instruction_models as inst_mod
from procedure.validation import validation


class ActionInstructionTheme(inst_mod.STDThemeInstWPD):
    def get_theme(self=inst_mod.STDThemeInstWPD, id_item=None):
        theme = ''
        if id_item:
            std_type = self.query.filter_by(id=id_item).first()
            if std_type:
                theme = std_type.id
        return theme

    def get_head_name(self=inst_mod.STDThemeInstWPD):
        return self.order, self.list_tab_name

    def get_data_list(self=inst_mod.STDThemeInstWPD):
        data = []
        count = 0
        if current_user.status_user == 'root':
            select = self.query.\
                order_by(self.index_theme.asc()).\
                limit(self.in_page).\
                offset(self.page * self.in_page).all()
            count = self.query.count()
            for item in select:
                data.append({'id': item.id,
                             'index_theme': item.index_theme,
                             'theme_instruction': item.theme_instruction})

        return self.order, data, count

    def get_to_add(self=inst_mod.STDThemeInstWPD):
        drop_field = []
        def_drop = []
        # type of field: inputField, checkList, dropField, dateField, floatField, intField
        type_field = [{'index_theme': 'intField',
                       'theme_instruction': 'inputField',
                       'time_in_theme_school': 'floatField',
                       'time_in_theme_briefing': 'floatField',
                       'percent_time_practice': 'intField'}]
        data = [{'id': -1,
                 'index_theme': '',
                 'theme_instruction': '',
                 'time_in_theme_school': '',
                 'time_in_theme_briefing': '',
                 'percent_time_practice': ''}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def new_records(self=inst_mod.STDThemeInstWPD):
        item = []
        respon = []
        field = ({'name': 'theme_instruction', 'item': self.theme_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 250})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.STDThemeInstWPD.query.filter_by(theme_instruction=self.theme_instruction).count()
        if select > 1:
            valid.update({'theme_instruction': 'Такая тема для инструкций уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon

    def get_to_edit(self=inst_mod.STDThemeInstWPD, id_edit=None):
        drop_field = []
        def_drop = []
        select = self.query.filter_by(id=id_edit).first()
        # type of field: inputField, checkList, dropField, dateField, floatField, intField
        type_field = [{'index_theme': 'intField',
                       'theme_instruction': 'inputField',
                       'time_in_theme_school': 'floatField',
                       'time_in_theme_briefing': 'floatField',
                       'percent_time_practice': 'intField'}]
        data = [{'id': select.id,
                 'index_theme': select.index_theme,
                 'theme_instruction': select.theme_instruction,
                 'time_in_theme_school': select.time_in_theme_school,
                 'time_in_theme_briefing': select.time_in_theme_briefing,
                 'percent_time_practice': select.percent_time_practice}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_record(self=inst_mod.STDThemeInstWPD):
        item = []
        field = ({'name': 'theme_instruction', 'item': self.theme_instruction, 'type': 'string', 'min_len': 1,
                  'max_len': 250})
        item.append({'field': field})
        valid = validation(item)
        select = inst_mod.STDThemeInstWPD.query.filter_by(theme_instruction=self.theme_instruction).count()
        if select > 1:
            valid.update({'theme_instruction': 'Такая тема для инструкций уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


