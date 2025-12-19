from app import db
import random
from flask_login import current_user
from sqlalchemy import and_

import models.risks_model as risk_mod
import models.division_models as div_mod
import models.working_models as work_mod
from procedure.validation import validation
import procedure.construct_drop as drop



class ActionMemberCommissionRisk(risk_mod.MemberCommissionRisk):
    def get_head_name(self=risk_mod.MemberCommissionRisk):
        return self.order, self.list_tab_name

    def get_data_list(self=risk_mod.MemberCommissionRisk):
        data = []
        count = self.query.filter_by(access_status=current_user.access_user).count()
        select = self.query.order_by(risk_mod.MemberCommissionRisk.id_role.asc()).\
            filter_by(access_status=current_user.access_user).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            if work_mod.Working.query.filter_by(id=item.id_member).first():
                member = work_mod.Working.query.filter_by(id=item.id_member).first()
                member_show = member.fio
            else:
                member_show = 'Удален'
            if risk_mod.STDRoleCommissionRisk.query.filter_by(id=item.id_role).first():
                role = risk_mod.STDRoleCommissionRisk.query.filter_by(id=item.id_role).first()
                show_role = role.name_role
            else:
                show_role = None
            data.append({'id': item.id,
                         'id_member': member_show,
                         'id_role': show_role})
        return self.order, data, count

    def get_to_add(self=risk_mod.MemberCommissionRisk):
        order = ['id', 'id_member']
        def_drop = []
        list_tab_name = [{'id_member': 'ФИО'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_member': 'checkList'}]
        check_list = drop.generate_check_list('MemberCommissionRisk')
        data = [{'id': -1,
                 'id_member': ''}]
        return order, data, list_tab_name, type_field, check_list, def_drop

    def get_to_edit(self=risk_mod.MemberCommissionRisk, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        order = ['id', 'id_role']
        drop_field = []
        def_drop = []
        list_tab_name = [{'id_role': 'Что утверждает'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'id_role': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('MemberCommissionRisk')
        if risk_mod.STDRoleCommissionRisk.query.filter_by(id=select.id_role).first():
            role_show = risk_mod.STDRoleCommissionRisk.query.filter_by(id=select.id_role).first()
            role_show = role_show.name_role
        else:
            role_show = None
        data = [{'id': select.id,
                 'id_role': role_show}]
        return order, data, list_tab_name, type_field, drop_field, def_drop

    def valid(self=risk_mod.MemberCommissionRisk):
        respon = []
        valid = {}
        valid.update({'valid': True})
        respon.append({'valid': valid})
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon

class ActionThemeRisksList(risk_mod.ThemeRisksList):
    def get_head_name(self=risk_mod.ThemeRisksList):
        return self.order, self.list_tab_name

    def get_data_list(self=risk_mod.ThemeRisksList):
        data = []
        count = self.query.filter_by(access_status=current_user.access_user).count()
        select = self.query.order_by(risk_mod.ThemeRisksList.index_theme_risks_list.asc()).\
            filter_by(access_status=current_user.access_user).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            data.append({'id': item.id,
                         'index_theme_risks_list': item.index_theme_risks_list,
                         'name_theme_risks_list': item.name_theme_risks_list})
        return self.order, data, count

    def get_to_add(self=risk_mod.ThemeRisksList):
        drop_field = []
        def_drop = []
        order = ['index_theme_risks_list',
                 'name_theme_risks_list']
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'index_theme_risks_list': 'inputField',
                       'name_theme_risks_list': 'inputField'}]
        data = [{'id': -1,
                 'index_theme_risks_list': '',
                 'name_theme_risks_list': ''}]
        return order, data, self.list_tab_name, type_field, drop_field, def_drop

    def add_records(self=risk_mod.ThemeRisksList):
        item = []
        field = ({'name': 'index_theme_risks_list', 'item': self.index_theme_risks_list, 'type': 'string', 'min_len': 1,
                  'max_len': 24})
        item.append({'field': field})
        field = ({'name': 'name_theme_risks_list', 'item': self.name_theme_risks_list, 'type': 'string', 'min_len': 8,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if self.name_theme_risks_list:
            select_theme = risk_mod.ThemeRisksList.query.\
                filter(and_(risk_mod.ThemeRisksList.name_theme_risks_list == self.name_theme_risks_list,
                            risk_mod.ThemeRisksList.access_status == current_user.access_user)).\
                count()
            if 0 < select_theme:
                valid.update({'name_theme_risks_list': 'Тема уже есть'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=risk_mod.ThemeRisksList, id_edit=-1):
        drop_field = []
        def_drop = []
        theme_risks = self.query.get(id_edit)
        # type of field: inputField, checkField, dropField, dropMaster, dropSlave, dateField, intField, floatField
        type_field = [{'index_theme_risks_list': 'inputField',
                       'name_theme_risks_list': 'inputField'}]

        data = [{'id': theme_risks.id,
                 'index_theme_risks_list': theme_risks.index_theme_risks_list,
                 'name_theme_risks_list': theme_risks.name_theme_risks_list}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=risk_mod.ThemeRisksList):
        item = []
        field = ({'name': 'index_theme_risks_list', 'item': self.index_theme_risks_list, 'type': 'string', 'min_len': 1,
                  'max_len': 24})
        item.append({'field': field})
        field = ({'name': 'name_theme_risks_list', 'item': self.name_theme_risks_list, 'type': 'string', 'min_len': 8,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if self.name_theme_risks_list:
            select_theme = risk_mod.ThemeRisksList.query.\
                filter(and_(risk_mod.ThemeRisksList.name_theme_risks_list == self.name_theme_risks_list,
                            risk_mod.ThemeRisksList.access_status == current_user.access_user)).\
                first()
            if select_theme.id != self.id:
                valid.update({'name_theme_risks_list': 'Тема уже есть'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionRisksList(risk_mod.RisksList):
    def get_head_name(self=risk_mod.RisksList):
        return self.order, self.list_tab_name

    def get_data_list(self=risk_mod.RisksList, id_theme=None):
        data = []
        count = self.query.filter_by(id_theme_risks=id_theme).count()
        select = self.query.order_by(risk_mod.RisksList.index_risks_list.asc()).\
            filter_by(id_theme_risks=id_theme).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            data.append({'id': item.id,
                         'index_risks_list': item.index_risks_list,
                         'name_risks_list': item.name_risks_list})
        return data, self.order, count

    def get_to_add(self=risk_mod.RisksList):
        drop_field = []
        def_drop = []
        order = ['index_risks_list',
                 'name_risks_list']
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'index_risks_list': 'inputField',
                       'name_risks_list': 'inputField'}]
        data = [{'id': -1,
                 'index_risks_list': '',
                 'name_risks_list': ''}]
        return order, data, self.list_tab_name, type_field, drop_field, def_drop

    def add_records(self=risk_mod.RisksList):
        item = []
        field = ({'name': 'index_risks_list', 'item': self.index_risks_list, 'type': 'string', 'min_len': 1,
                  'max_len': 24})
        item.append({'field': field})
        field = ({'name': 'name_risks_list', 'item': self.name_risks_list, 'type': 'string', 'min_len': 8,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if self.name_risks_list:
            select_theme = risk_mod.RisksList.query.\
                filter(and_(risk_mod.RisksList.id_theme_risks == self.id_theme_risks,
                            risk_mod.RisksList.name_risks_list == self.name_risks_list)).\
                count()
            if 0 < select_theme:
                valid.update({'name_risks_list': 'Риск уже есть'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=risk_mod.RisksList, id_edit=-1):
        drop_field = []
        def_drop = []
        risks_list = self.query.get(id_edit)
        # type of field: inputField, checkField, dropField, dropMaster, dropSlave, dateField, intField, floatField
        type_field = [{'index_risks_list': 'inputField',
                       'name_risks_list': 'inputField'}]

        data = [{'id': risks_list.id,
                 'index_risks_list': risks_list.index_risks_list,
                 'name_risks_list': risks_list.name_risks_list}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=risk_mod.RisksList):
        item = []
        field = ({'name': 'index_risks_list', 'item': self.index_risks_list, 'type': 'string', 'min_len': 1,
                  'max_len': 24})
        item.append({'field': field})
        field = ({'name': 'name_risks_list', 'item': self.name_risks_list, 'type': 'string', 'min_len': 8,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if self.name_risks_list:
            select_theme = risk_mod.RisksList.query.\
                filter(and_(risk_mod.RisksList.id_theme_risks == self.id_theme_risks,
                            risk_mod.RisksList.name_risks_list == self.name_risks_list)).\
                count()
            if 1 < select_theme:
                valid.update({'name_risks_list': 'Риск уже есть'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionCardRisksListEvent(risk_mod.RisksListEvent):
    def get_head_name(self=risk_mod.RisksListEvent):
        return self.order, self.list_tab_name

    def get_data_list(self=risk_mod.RisksListEvent):
        data = []

        # Основной запрос с пагинацией и фильтрацией
        query = (risk_mod.RisksListEvent.query
                 .join(risk_mod.RisksList, risk_mod.RisksList.id == risk_mod.RisksListEvent.id_risks_list)
                 .join(risk_mod.ThemeRisksList, risk_mod.ThemeRisksList.id == risk_mod.RisksList.id_theme_risks)
                 .filter(risk_mod.ThemeRisksList.access_status == current_user.access_user))

        # Получаем общее количество записей с учетом фильтрации
        total_count = query.count()

        # Применяем сортировку и пагинацию
        select = (query.order_by(risk_mod.ThemeRisksList.index_theme_risks_list.asc(),
                                 risk_mod.RisksList.index_risks_list.asc(),
                                 risk_mod.RisksListEvent.index_dangerous_event.asc())
                  .limit(self.in_page)
                  .offset(self.page * self.in_page)
                  .all())

        for item in select:
            # Получаем связанные данные
            risks_list = risk_mod.RisksList.query.get(item.id_risks_list)
            theme_risks_list = risk_mod.ThemeRisksList.query.get(risks_list.id_theme_risks)

            # Обрабатываем уровень профессионального риска
            level_professional_risk = (risk_mod.STDLevelRisk.query.get(item.level_professional_risk).level_risk
                                       if item.level_professional_risk else 'None')

            # Обрабатываем вероятность возникновения
            probability_occurrence = (
                risk_mod.STDWeightingFactor.query.get(item.probability_occurrence).weighting_factor
                if item.probability_occurrence else 'None')

            # Обрабатываем тяжесть ущерба
            severity_damage = (risk_mod.STDWeightingFactor.query.get(item.severity_damage).weighting_factor
                               if item.severity_damage else 'None')

            # Обрабатываем приемлемость риска
            risk_acceptability = (risk_mod.STDRiskAcceptability.query.get(item.risk_acceptability).risk_acceptability
                                  if item.risk_acceptability else 'None')

            # Формируем строку для id_risks_list
            show_risks_list = f"{theme_risks_list.name_theme_risks_list} - {risks_list.name_risks_list} - {item.name_dangerous_event}" if risks_list else 'None'

            # Формируем индекс опасного события
            event_index = f"{theme_risks_list.index_theme_risks_list}{risks_list.index_risks_list}{item.index_dangerous_event}"

            data.append({
                'id': item.id,
                'index_dangerous_event': event_index,
                'name_dangerous_event': show_risks_list,
                'consequences': item.consequences,
                'severity_damage': severity_damage,
                'probability_occurrence': probability_occurrence,
                'value_risk_indicator': item.value_risk_indicator,
                'level_professional_risk': level_professional_risk,
                'risk_acceptability': risk_acceptability,
                'existing_measures': item.existing_measures
            })

        return data, self.order, total_count

    def get_to_edit(self=risk_mod.RisksListEvent, id_edit=-1):
        event = self.query.get(id_edit)

        list_tab_name = [{
            'consequences': 'Последствия',
            'severity_damage': 'Тяжесть ущерба',
            'probability_occurrence': 'Вероятность возникновения',
            'value_risk_indicator': 'Расчетный показатель риска',
            'level_professional_risk': 'Уровень профессионального риска',
            'risk_acceptability': 'Приемлемость риска',
            'existing_measures': 'Существующие решения'
        }]

        type_field = [{
            'consequences': 'inputField',
            'severity_damage': 'dropField',
            'probability_occurrence': 'dropField',
            # 'value_risk_indicator': 'inputField',
            'level_professional_risk': 'dropField',
            'risk_acceptability': 'dropField',
            'existing_measures': 'inputField'
        }]

        # Генерация выпадающих списков
        drop_field, def_drop = drop.generate_drop('CardRisksListEvent', id_edit)

        data = [{
            'id': event.id,
            'consequences': event.consequences,
            'severity_damage': event.severity_damage,
            'probability_occurrence': event.probability_occurrence,
            # 'value_risk_indicator': event.value_risk_indicator,
            'level_professional_risk': event.level_professional_risk,
            'risk_acceptability': event.risk_acceptability,
            'existing_measures': event.existing_measures
        }]

        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=risk_mod.RisksListEvent):
        item = []
        # Валидация обязательных полей
        if self.consequences:
            field = {'name': 'consequences', 'item': self.consequences,
                     'type': 'string', 'min_len': 5, 'max_len': 500}
            item.append({'field': field})
        valid = validation(item)
        if valid['valid']:
            db.session.commit()
        return [{'valid': valid}]

    import random

    def import_risks(self=risk_mod.RisksListEvent, file_path=None):

        # # Выводим содержимое ThemeRisksList
        # print("\n=== ThemeRisksList ===")
        # themes = risk_mod.ThemeRisksList.query.all()
        # for theme in themes:
        #     print(f"ID: {theme.id} | Index: {theme.index_theme_risks_list} | Name: {theme.name_theme_risks_list}")
        #
        # # Выводим содержимое RisksList
        # print("\n=== RisksList ===")
        # risks = risk_mod.RisksList.query.all()
        # for risk in risks:
        #     theme_name = risk_mod.ThemeRisksList.query.get(
        #         risk.id_theme_risks).name_theme_risks_list if risk.id_theme_risks else None
        #     print(
        #         f"ID: {risk.id} | Theme ID: {risk.id_theme_risks} ({theme_name}) | Index: {risk.index_risks_list} | Name: {risk.name_risks_list}")
        #
        # # Выводим содержимое RisksListEvent
        # print("\n=== RisksListEvent ===")
        # events = risk_mod.RisksListEvent.query.all()
        # for event in events:
        #     risk_name = risk_mod.RisksList.query.get(
        #         event.id_risks_list).name_risks_list if event.id_risks_list else None
        #     theme_id = risk_mod.RisksList.query.get(event.id_risks_list).id_theme_risks if event.id_risks_list else None
        #     theme_name = risk_mod.ThemeRisksList.query.get(theme_id).name_theme_risks_list if theme_id else None
        #
        #     print(f"ID: {event.id} | Risk ID: {event.id_risks_list} ({risk_name})")
        #     print(f"   Theme: {theme_id} ({theme_name}) | Event Index: {event.index_dangerous_event}")
        #     print(f"   Event Name: {event.name_dangerous_event}")
        #     print(f"   Consequences: {event.consequences}")
        #     print(f"   Measures: {event.existing_measures[:50]}..." if event.existing_measures else "   Measures: None")

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        entries = content.split('\n\n')
        imported_count = 0
        acceptability_options = ['Приемлемый', 'Допустимый']

        for entry in entries:
            if not entry.strip():
                continue
            # Разделяем основную часть и меры защиты
            parts = entry.split('Технические:')
            main_part = parts[0].strip()
            measures_part = 'Технические:' + parts[1].strip() if len(parts) > 1 else ''

            # Парсим основную часть
            main_data = [x.strip() for x in main_part.split('|')]
            if len(main_data) < 9:
                continue

            # Получаем и разбираем индекс
            full_index = main_data[0].strip()
            theme_part, risk_part, event_part = full_index.split('.')

            # Форматируем индексы для БД
            db_theme_index = f"{theme_part.zfill(2)}."
            db_risk_index = f"{risk_part.zfill(2)}."
            db_event_index = f"{event_part.zfill(2)}."

            # Ищем тему
            theme = risk_mod.ThemeRisksList.query.filter_by(
                index_theme_risks_list=db_theme_index
            ).first()

            if not theme:
                print(f"Тема с индексом {db_theme_index} не найдена, пропускаем запись")
                continue

            # Ищем риск
            risk = risk_mod.RisksList.query.filter_by(
                id_theme_risks=theme.id,
                index_risks_list=db_risk_index
            ).first()

            if not risk:
                print(f"Риск с индексом {db_risk_index} не найден, пропускаем запись")
                continue

            # Ищем существующее событие
            event = risk_mod.RisksListEvent.query.filter_by(
                id_risks_list=risk.id,
                index_dangerous_event=db_event_index
            ).first()

            # Подготовка данных
            event_data = {
                'name_dangerous_event': main_data[3].strip(),
                'name_source_danger': main_data[3].strip(),
                'consequences': main_data[4].strip(),
                'existing_measures': measures_part,
                'value_risk_indicator': int(main_data[7].strip())
            }

            # Весовые коэффициенты
            severity_value = int(main_data[5].strip())
            severity = risk_mod.STDWeightingFactor.query.filter_by(
                weighting_factor=severity_value).first()
            if not severity:
                severity = risk_mod.STDWeightingFactor(weighting_factor=severity_value)
                db.session.add(severity)
                db.session.flush()
            event_data['severity_damage'] = severity.id

            probability_value = int(main_data[6].strip())
            probability = risk_mod.STDWeightingFactor.query.filter_by(
                weighting_factor=probability_value).first()
            if not probability:
                probability = risk_mod.STDWeightingFactor(weighting_factor=probability_value)
                db.session.add(probability)
                db.session.flush()
            event_data['probability_occurrence'] = probability.id

            # Уровень риска
            level_name = main_data[8].strip()
            level = risk_mod.STDLevelRisk.query.filter_by(level_risk=level_name).first()
            if not level:
                level = risk_mod.STDLevelRisk(level_risk=level_name)
                db.session.add(level)
                db.session.flush()
            event_data['level_professional_risk'] = level.id

            # Приемлемость риска
            acceptability_name = random.choice(acceptability_options)
            acceptability = risk_mod.STDRiskAcceptability.query.filter_by(
                risk_acceptability=acceptability_name).first()
            if not acceptability:
                acceptability = risk_mod.STDRiskAcceptability(risk_acceptability=acceptability_name)
                db.session.add(acceptability)
                db.session.flush()
            event_data['risk_acceptability'] = acceptability.id

            if event:
                # Обновляем существующую запись
                for key, value in event_data.items():
                    setattr(event, key, value)
            else:
                # Создаем новую запись
                event = risk_mod.RisksListEvent(
                    id_risks_list=risk.id,
                    index_dangerous_event=db_event_index,
                    **event_data
                )
                db.session.add(event)

            db.session.commit()
            imported_count += 1


        return {'success': True, 'message': f'Успешно импортировано {imported_count} записей'}

class ActionEventForDivPos(risk_mod.EventForDivPos):
    def get_head_name(self=risk_mod.EventForDivPos):
        list_tab_name = [{'id_div_position': 'Профессии'}]
        return self.order, list_tab_name



    def get_data_list(self=risk_mod.EventForDivPos, id_event=None):
        data = []
        order = ['id', 'id_div_position']
        count = self.query.\
            filter(and_(self.id_event == id_event, self.access_status == current_user.access_user)).count()
        select_div_position = self.query.\
            filter(and_(self.id_event == id_event, self.access_status == current_user.access_user)).\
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
        return order, data, count

    def get_to_add(self=risk_mod.EventForDivPos, id_event=None):
        order = ['id', 'id_div_position']
        data = []
        list_tab_name = []
        type_field = []
        def_drop = []
        list_tab_name.append({'id_div_position': 'Профессии'})
        # type of field: inputField, checkList, dropField, dateField
        type_field.append({'id_div_position': 'checkList'})
        check_list = drop.generate_check_list('event_for_div', id_event)
        data.append({'id': -1,
                     'id_div_position': ''})
        return order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=risk_mod.EventForDivPos):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]

class ActionRisksListEvent(risk_mod.RisksListEvent):
    def get_head_name(self=risk_mod.RisksListEvent):

        list_tab_name = [{'index_dangerous_event': 'Индекс события',
                          'name_dangerous_event': 'Опасное событие'}]

        return self.order, list_tab_name

    def get_data_list(self=risk_mod.RisksListEvent, id_risks=None):
        data = []
        count = self.query.filter_by(id_risks_list=id_risks).count()
        select = self.query.order_by(risk_mod.RisksListEvent.index_dangerous_event.asc()).\
            filter_by(id_risks_list=id_risks).\
            limit(self.in_page).\
            offset(self.page * self.in_page).\
            all()
        for item in select:
            data.append({'id': item.id,
                         'index_dangerous_event': item.index_dangerous_event,
                         'name_dangerous_event': item.name_dangerous_event})
        return data, self.order, count

    def get_to_add(self=risk_mod.RisksListEvent):
        drop_field = []
        def_drop = []
        order = ['index_dangerous_event',
                 'name_dangerous_event']
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        type_field = [{'index_dangerous_event': 'inputField',
                       'name_dangerous_event': 'inputField'}]
        data = [{'id': -1,
                 'index_dangerous_event': '',
                 'name_dangerous_event': ''}]
        return order, data, self.list_tab_name, type_field, drop_field, def_drop

    def add_records(self=risk_mod.RisksListEvent):
        item = []
        field = ({'name': 'index_dangerous_event', 'item': self.index_dangerous_event, 'type': 'string', 'min_len': 1,
                  'max_len': 24})
        item.append({'field': field})
        field = ({'name': 'name_dangerous_event', 'item': self.name_dangerous_event, 'type': 'string', 'min_len': 8,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if self.name_dangerous_event:
            select_theme = risk_mod.RisksListEvent.query.\
                filter(and_(risk_mod.RisksListEvent.id_risks_list == self.id_risks_list,
                            risk_mod.RisksListEvent.name_dangerous_event == self.name_dangerous_event)).\
                count()
            if 0 < select_theme:
                valid.update({'name_dangerous_event': 'Опасное событие уже есть'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=risk_mod.RisksListEvent, id_edit=-1):
        drop_field = []
        def_drop = []
        risks_list = self.query.get(id_edit)
        # type of field: inputField, checkField, dropField, dropMaster, dropSlave, dateField, intField, floatField
        type_field = [{'index_dangerous_event': 'inputField',
                       'name_dangerous_event': 'inputField'}]

        data = [{'id': risks_list.id,
                 'index_dangerous_event': risks_list.index_dangerous_event,
                 'name_dangerous_event': risks_list.name_dangerous_event}]
        return self.order, data, self.list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=risk_mod.RisksListEvent):
        item = []
        field = ({'name': 'index_dangerous_event', 'item': self.index_dangerous_event, 'type': 'string', 'min_len': 1,
                  'max_len': 24})
        item.append({'field': field})
        field = ({'name': 'name_dangerous_event', 'item': self.name_dangerous_event, 'type': 'string', 'min_len': 8,
                  'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if self.name_dangerous_event:
            select_theme = risk_mod.RisksListEvent.query.\
                filter(and_(risk_mod.RisksListEvent.id_risks_list == self.id_risks_list,
                            risk_mod.RisksListEvent.name_dangerous_event == self.name_dangerous_event)).\
                count()
            if 1 < select_theme:
                valid.update({'name_dangerous_event': 'Опасное событие уже есть'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]
    

class ActionSTDWeightingFactor(risk_mod.STDWeightingFactor):

    def add_std_weight(self=risk_mod.STDWeightingFactor):
        item = []
        respon = []
        field = ({'name': 'weighting_factor', 'item': self.weighting_factor, 'type': 'integer'})
        item.append({'field': field})
        valid = validation(item)
        select = risk_mod.STDWeightingFactor.query.filter_by(weighting_factor=self.weighting_factor).count()
        if select > 0:
            valid.update({'item': 'Данная величина уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDLevelRisk(risk_mod.STDLevelRisk):
    def add_std_level_risks(self=risk_mod.STDLevelRisk):
        item = []
        respon = []
        field = ({'name': 'level_risk', 'item': self.level_risk, 'type': 'string', 'min_len': 3,
                  'max_len': 12})
        item.append({'field': field})
        valid = validation(item)
        select = risk_mod.STDLevelRisk.query.filter_by(level_risk=self.level_risk).count()
        if select > 0:
            valid.update({'item': 'Такой уровень риска уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDRiskAcceptability(risk_mod.STDRiskAcceptability):
    def add_std_risk_acceptability(self=risk_mod.STDRiskAcceptability):
        item = []
        respon = []
        field = ({'name': 'risk_acceptability', 'item': self.risk_acceptability, 'type': 'string', 'min_len': 3,
                  'max_len': 12})
        item.append({'field': field})
        valid = validation(item)
        select = risk_mod.STDRiskAcceptability.query.filter_by(risk_acceptability=self.risk_acceptability).count()
        if select > 0:
            valid.update({'item': 'Такой уровень приемлемости уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
