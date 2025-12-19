from app import db
from flask_login import current_user
from sqlalchemy import or_, and_
import datetime

import models.working_models as work_mod
import models.subject_models as subj_mod
from procedure.validation import validation
import logic_models.group_siz_logic as group_siz_log
import logic_models.division_logic as div_log
import models.division_models as div_mod
import procedure.construct_drop as drop
import models.group_siz_models as siz_mod


class ActionWorking(work_mod.Working):
    def main_position_add(self=work_mod.Working, id_pos=None):
        main_position = div_mod.STDPosType.query.filter_by(pos_type='Основная').first()
        if work_mod.WorkingPosition.query.\
                join(div_mod.AllPosition, div_mod.AllPosition.id_position_type == main_position.id).\
                filter(and_(work_mod.WorkingPosition.id_working == self.id,
                            work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id)).first():
            position_working = work_mod.WorkingPosition.query.\
                join(div_mod.AllPosition, div_mod.AllPosition.id_position_type == main_position.id).\
                filter(and_(work_mod.WorkingPosition.id_working == self.id,
                            work_mod.WorkingPosition.id_all_position == div_mod.AllPosition.id)).first()
            if position_working.id_all_position != id_pos:
                position_working.id_all_position = id_pos
                db.session.add(position_working)
                db.session.commit()
        else:
            position_working = work_mod.WorkingPosition(id_working=self.id,
                                                        id_all_position=id_pos)
            db.session.add(position_working)
            db.session.commit()
        return False

    def get_slave_drop(self=work_mod.Working, id_master=None):
        drop_field = drop.generate_drop(table_name='SlavePosition', id_edit=id_master)
        return drop_field

    def get_list_tab_work(self=work_mod.Working):
        list_tab = []
        access = current_user.access_user
        if current_user.status_user == 'root':
            records = self.query.all()
        else:
            records = self.query.\
                join(div_mod.Division, self.id_division == div_mod.Division.id).\
                filter(or_(div_mod.Division.access_status == access,
                           div_mod.Division.access_status == 'all')).all()

        for item in records:
            list_tab.append(item.personnel_number)
        return list_tab

    def get_to_add(self=work_mod.Working):
        list_tab_name = [{'fio': 'ФИО',
                          'id_division': 'Служба',
                          'id_position': 'Основная должность/профессия',
                          'id_electric': 'Группа',
                          'id_rating': 'Разряд',
                          'personnel_number': 'Табельный №',
                          'id_financially_responsible_division': 'Мол в службе',
                          'id_gender_working': 'Пол',
                          'date_begin': 'Устройство',
                          'date_change': 'Перевод',
                          'id_winter_clothes': 'Зимняя одежда',
                          'id_summer_clothes': 'Летняя одежда',
                          'id_winter_footwear': 'Зимняя обувь',
                          'id_summer_footwear': 'Летняя обувь',
                          'id_head_size': 'Шапка',
                          'id_gas_mask_size': 'Противогаз',
                          'id_mask_size': 'Респиратор',
                          'id_mittens': 'Рукавицы',
                          'id_gloves': 'Перчатки'}]
        # type of field: inputField, checkField, dropField, dropMaster, dropSlave, dateField, intField, floatField
        type_field = [{'fio': 'inputField',
                       'id_division': 'dropMaster',
                       'id_position': 'dropSlave',
                       'id_electric': 'dropField',
                       'id_rating': 'dropField',
                       'personnel_number': 'inputField',
                       'id_financially_responsible_division': 'dropField',
                       'id_gender_working': 'dropField',
                       'date_begin': 'dateField',
                       'date_change': 'dateField',
                       'id_winter_clothes': 'dropField',
                       'id_summer_clothes': 'dropField',
                       'id_winter_footwear': 'dropField',
                       'id_summer_footwear': 'dropField',
                       'id_head_size': 'dropField',
                       'id_gas_mask_size': 'dropField',
                       'id_mask_size': 'dropField',
                       'id_mittens': 'dropField',
                       'id_gloves': 'dropField'}]
        drop_field, def_drop, def_div, def_pos = drop.generate_drop(table_name='Working_add')
        data = [{'fio': '',
                 'id_division': '',
                 'id_position': '',
                 'id_electric': '',
                 'id_rating': '',
                 'personnel_number': '',
                 'id_financially_responsible_division': '',
                 'id_gender_working': '',
                 'date_begin': '',
                 'date_change': '',
                 'id_winter_clothes': '',
                 'id_summer_clothes': '',
                 'id_winter_footwear': '',
                 'id_summer_footwear': '',
                 'id_head_size': '',
                 'id_gas_mask_size': '',
                 'id_mask_size': '',
                 'id_mittens': '',
                 'id_gloves': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def get_head_name(self=work_mod.Working):
        list_tab_name = [{'fio': 'ФИО',
                          'id_division': 'Служба',
                          'id_position': 'Основная должность/профессия',
                          'id_electric': 'Группа',
                          'id_rating': 'Разряд'}]
        return self.order, list_tab_name

    def get_data_list(self=work_mod.Working):
        data = []
        if current_user.status_user == 'root':
            select_working = self.query.\
                order_by(self.fio.asc()).\
                limit(self.in_page).\
                offset(self.page * self.in_page).\
                all()
            count = self.query.\
                order_by(self.fio.asc()).\
                count()
        else:
            access = current_user.access_user
            select_working = work_mod.Working.query.\
                join(div_mod.Division).filter(or_(div_mod.Division.access_status == access,
                                                  div_mod.Division.access_status == 'all')).\
                filter(work_mod.Working.id_division == div_mod.Division.id).\
                order_by(work_mod.Working.fio.asc()).\
                limit(work_mod.Working.in_page).\
                offset(work_mod.Working.page * work_mod.Working.in_page).\
                all()

            count = work_mod.Working.query.\
                join(div_mod.Division).filter(or_(div_mod.Division.access_status == access,
                                                  div_mod.Division.access_status == 'all')).\
                filter(work_mod.Working.id_division == div_mod.Division.id).\
                order_by(work_mod.Working.fio.asc()).\
                count()
        for working in select_working:
            if working.id_division:
                division = div_mod.Division.query.filter_by(id=working.id_division).first()
                show_division = division.division
            else:
                show_division = 'Не назначено'
            position = ActionWorking.get_position_working(working, 'Основная')
            if position:
                show_position = position.position
            else:
                show_position = 'Не назначено'
            data.append({'id': working.id,
                         'fio': working.fio,
                         'id_division': show_division,
                         'id_position': show_position,
                         'id_electric': ActionSTDElectric.get_electric(id_item=working.id_electric),
                         'id_rating': ActionSTDRating.get_rating(id_item=working.id_rating)})
        return self.order, data, count

    def info_head(self=work_mod.Working):
        list_tab_name = [{'personnel_number': 'Табельный №',
                          'id_financially_responsible_division': 'Мол в службе',
                          'id_gender_working': 'Пол',
                          'date_begin': 'Устройство',
                          'date_change': 'Перевод',
                          'id_winter_clothes': 'Зимняя одежда',
                          'id_summer_clothes': 'Летняя одежда',
                          'id_winter_footwear': 'Зимняя обувь',
                          'id_summer_footwear': 'Летняя обувь',
                          'id_head_size': 'Шапка',
                          'id_gas_mask_size': 'Противогаз',
                          'id_mask_size': 'Респиратор',
                          'id_mittens': 'Рукавицы',
                          'id_gloves': 'Перчатки'}]
        return self.order, list_tab_name

    def get_info(self=work_mod.Working, id_master=-1):
        working = work_mod.Working.query.filter_by(id=id_master).first()
        if working.date_begin:
            test_date = datetime.datetime.strptime(str(working.date_begin), '%Y-%m-%d').date()
            date_begin = test_date.strftime("%d.%m.%Y")
        else:
            date_begin = ''

        if working.date_change:
            test_date = datetime.datetime.strptime(str(working.date_change), '%Y-%m-%d').date()
            date_change = test_date.strftime("%d.%m.%Y")
        else:
            date_change = ''

        list_tab_name = [{'personnel_number': working.personnel_number,
                          'id_financially_responsible_division':
                              div_log.ActionDivision.get_name_division(id_item=
                                                                       working.id_financially_responsible_division),
                          'id_gender_working': ActionSTDGender.get_gender(id_item=working.id_gender_working),
                          'date_begin': date_begin,
                          'date_change': date_change,
                          'id_winter_clothes': ActionSTDClothes.get_clothes(id_item=working.id_winter_clothes),
                          'id_summer_clothes': ActionSTDClothes.get_clothes(id_item=working.id_summer_clothes),
                          'id_winter_footwear': ActionSTDFootwear.get_footwear(id_item=working.id_winter_footwear),
                          'id_summer_footwear': ActionSTDFootwear.get_footwear(id_item=working.id_summer_footwear),
                          'id_head_size': ActionSTDHead.get_head(id_item=working.id_head_size),
                          'id_gas_mask_size': ActionSTDGasMask.get_gas_mask(id_item=working.id_gas_mask_size),
                          'id_mask_size': ActionSTDMask.get_mask(id_item=working.id_mask_size),
                          'id_mittens': ActionSTDMittens.get_mittens(id_item=working.id_mittens),
                          'id_gloves': ActionSTDGloves.get_gloves(id_item=working.id_gloves)}]
        return self.order, list_tab_name, working.fio

    def get_to_edit(self=work_mod.Working, id_edit=-1):
        working = self.query.get(id_edit)
        list_tab_name = [{'fio': 'ФИО',
                          'id_division': 'Служба',
                          'id_position': 'Основная должность/ профессия',
                          'id_electric': 'Группа',
                          'id_rating': 'Разряд',
                          'personnel_number': 'Табельный №',
                          'id_financially_responsible_division': 'Мол в службе',
                          'id_gender_working': 'Пол',
                          'date_begin': 'Устройство',
                          'date_change': 'Перевод',
                          'id_winter_clothes': 'Зимняя одежда',
                          'id_summer_clothes': 'Летняя одежда',
                          'id_winter_footwear': 'Зимняя обувь',
                          'id_summer_footwear': 'Летняя обувь',
                          'id_head_size': 'Шапка',
                          'id_gas_mask_size': 'Противогаз',
                          'id_mask_size': 'Респиратор',
                          'id_mittens': 'Рукавицы',
                          'id_gloves': 'Перчатки'}]
        # type of field: inputField, checkField, dropField, dropMaster, dropSlave, dateField, intField, floatField
        type_field = [{'fio': 'inputField',
                       'id_division': 'dropMaster',
                       'id_position': 'dropSlave',
                       'id_electric': 'dropField',
                       'id_rating': 'dropField',
                       'personnel_number': 'inputField',
                       'id_financially_responsible_division': 'dropField',
                       'id_gender_working': 'dropField',
                       'date_begin': 'dateField',
                       'date_change': 'dateField',
                       'id_winter_clothes': 'dropField',
                       'id_summer_clothes': 'dropField',
                       'id_winter_footwear': 'dropField',
                       'id_summer_footwear': 'dropField',
                       'id_head_size': 'dropField',
                       'id_gas_mask_size': 'dropField',
                       'id_mask_size': 'dropField',
                       'id_mittens': 'dropField',
                       'id_gloves': 'dropField'}]
        drop_field, def_drop, def_div, def_pos = drop.generate_drop('Working_edit', id_edit)
        if working.date_change:
            change = working.date_change.strftime("%Y-%m-%d")
        else:
            change = datetime.datetime.now().strftime("%Y-%m-%d")
        if working.date_begin:
            begins = working.date_begin.strftime("%Y-%m-%d")
        else:
            begins = datetime.datetime.now().strftime("%Y-%m-%d")

        data = [{'id': working.id,
                 'fio': working.fio,
                 'id_division': def_div,
                 'id_position': def_pos,
                 'id_electric': working.id_electric,
                 'id_rating': working.id_rating,
                 'personnel_number': working.personnel_number,
                 'id_financially_responsible_division': working.id_financially_responsible_division,
                 'id_gender_working': working.id_gender_working,
                 'date_begin': begins,
                 'date_change': change,
                 'id_winter_clothes': working.id_winter_clothes,
                 'id_summer_clothes': working.id_summer_clothes,
                 'id_winter_footwear': working.id_winter_footwear,
                 'id_summer_footwear': working.id_summer_footwear,
                 'id_head_size': working.id_head_size,
                 'id_gas_mask_size': working.id_gas_mask_size,
                 'id_mask_size': working.id_mask_size,
                 'id_mittens': working.id_mittens,
                 'id_gloves': working.id_gloves}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_working(self=work_mod.Working):
        item = []
        field = ({'name': 'fio', 'item': self.fio, 'type': 'string', 'min_len': 8, 'max_len': 100})
        item.append({'field': field})
        if self.personnel_number:
            field = ({'name': 'personnel_number', 'item': self.personnel_number, 'type': 'string', 'min_len': 8,
                      'max_len': 32})
            item.append({'field': field})
        valid = validation(item)
        if self.personnel_number:
            select_ikar = work_mod.Working.query.filter_by(personnel_number=self.personnel_number).all()
            for item in select_ikar:
                if item.id != self.id:
                    valid.update({'personnel_number': 'Табельный № занят'})
                    valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]

    def add_working(self=work_mod.Working):
        item = []
        field = ({'name': 'fio', 'item': self.fio, 'type': 'string', 'min_len': 8, 'max_len': 100})
        item.append({'field': field})
        if self.personnel_number:
            field = ({'name': 'personnel_number', 'item': self.personnel_number, 'type': 'string', 'min_len': 8,
                      'max_len': 32})
            item.append({'field': field})
        valid = validation(item)
        if self.personnel_number:
            select_tab = work_mod.Working.query.filter_by(personnel_number=self.personnel_number).count()
            if 0 < select_tab:
                valid.update({'personnel_number': 'Табельный № занят'})
                valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_position_working(self=work_mod.Working, type_position=None):
        select_type_pos = None
        if type_position:
            select_type_pos = div_mod.STDPosType.query.filter_by(pos_type=type_position).first()
        if select_type_pos:
            id_type = select_type_pos.id
            if type_position == 'Основная':
                select_position_working = div_mod.AllPosition.query.\
                    join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == self.id).\
                    filter(and_(div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position,
                                div_mod.AllPosition.id_position_type == id_type)).first()
            else:
                select_position_working = div_mod.AllPosition.query.\
                    join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == self.id).\
                    filter(and_(div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position,
                                div_mod.AllPosition.id_position_type == id_type)).all()
        else:
            select_position_working = div_mod.AllPosition.query. \
                join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == self.id). \
                filter(div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position).all()
        return select_position_working

    def get_size_working_siz(self=work_mod.Working, type_siz=None):
        show_size_working = None
        if type_siz:
            if type_siz.type_size == 'зимняя одежда':
                if self.id_winter_clothes is not None:
                    if work_mod.STDClothes.query.filter_by(id=self.id_winter_clothes).first():
                        size = work_mod.STDClothes.query.filter_by(id=self.id_winter_clothes).first()
                        show_size_working = size.size_clothes
            elif type_siz.type_size == 'летняя одежда':
                if self.id_summer_clothes is not None:
                    if work_mod.STDClothes.query.filter_by(id=self.id_summer_clothes).first():
                        size = work_mod.STDClothes.query.filter_by(id=self.id_summer_clothes).first()
                        show_size_working = size.size_clothes
            elif type_siz.type_size == 'зимняя обувь':
                if self.id_winter_footwear is not None:
                    if work_mod.STDFootwear.query.filter_by(id=self.id_winter_footwear).first():
                        size = work_mod.STDFootwear.query.filter_by(id=self.id_winter_footwear).first()
                        show_size_working = size.size_footwear
            elif type_siz.type_size == 'летняя обувь':
                if self.id_summer_footwear is not None:
                    if work_mod.STDFootwear.query.filter_by(id=self.id_summer_footwear).first():
                        size = work_mod.STDFootwear.query.filter_by(id=self.id_summer_footwear).first()
                        show_size_working = size.size_footwear
            elif type_siz.type_size == 'голова':
                if self.id_head_size is not None:
                    if work_mod.STDHead.query.filter_by(id=self.id_head_size).first():
                        size = work_mod.STDHead.query.filter_by(id=self.id_head_size).first()
                        show_size_working = size.size_head
            elif type_siz.type_size == 'противогаз':
                if self.id_gas_mask_size is not None:
                    if work_mod.STDGasMask.query.filter_by(id=self.id_gas_mask_size).first():
                        size = work_mod.STDGasMask.query.filter_by(id=self.id_gas_mask_size).first()
                        show_size_working = size.size_gas_mask
            elif type_siz.type_size == 'респиратор':
                if self.id_mask_size is not None:
                    if work_mod.STDMask.query.filter_by(id=self.id_mask_size).first():
                        size = work_mod.STDMask.query.filter_by(id=self.id_mask_size).first()
                        show_size_working = size.size_mask
            elif type_siz.type_size == 'перчатки':
                if self.id_mittens is not None:
                    if work_mod.STDMittens.query.filter_by(id=self.id_mittens).first():
                        size = work_mod.STDMittens.query.filter_by(id=self.id_mittens).first()
                        show_size_working = size.size_mittens
            elif type_siz.type_size == 'руковицы':
                if self.id_gloves is not None:
                    if work_mod.STDGloves.query.filter_by(id=self.id_gloves).first():
                        size = work_mod.STDGloves.query.filter_by(id=self.id_gloves).first()
                        show_size_working = size.size_gloves
            elif type_siz.type_size == 'нет':
                show_size_working = 'нет'
        return str(show_size_working)

    def get_subject_working(self=work_mod.WorkingPosition):
        name_subject = 'Не назначено'
        if subj_mod.Subject.query. \
                join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_division == self.id_division). \
                filter(subj_mod.Subject.id == subj_mod.SubjectDiv.id_subject). \
                first():
            select_subject = subj_mod.Subject.query. \
                join(subj_mod.SubjectDiv, subj_mod.SubjectDiv.id_division == self.id_division). \
                filter(subj_mod.Subject.id == subj_mod.SubjectDiv.id_subject). \
                first()
            name_subject = select_subject.name_subject
        return name_subject

    def get_group_siz_working(self=work_mod.Working):
        list_group = []
        select_group_siz = siz_mod.GroupSiz.query.\
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id_working == self.id).\
            join(div_mod.AllPosition, div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position).\
            filter(siz_mod.GroupSiz.id == div_mod.AllPosition.id_group_siz).\
            all()
        for item_group_siz in select_group_siz:
            gender_group_siz = siz_mod.GroupSiz.query.\
                join(work_mod.STDGender, work_mod.STDGender.id == self.id_gender_working).\
                filter(and_(siz_mod.GroupSiz.id_gender == work_mod.STDGender.id,
                            item_group_siz.name_group_siz == siz_mod.GroupSiz.name_group_siz)).\
                first()
            list_group.append(gender_group_siz)

        return list_group

    def get_fio_responsible_division(self=work_mod.Working, division_id=None):
        if self.query.filter_by(id_financially_responsible_division=division_id).first():
            select_working = self.query.filter_by(id_financially_responsible_division=division_id).first()
            fio = select_working.fio.split()
            fio_show = f'{fio[1][0]}.{fio[2][0]}. {fio[0]}'
        else:
            fio_show = ''

        return fio_show

class ActionMemberCommissionExamGraphics(work_mod.MemberCommissionExamGraphics):
    def get_head_name(self=work_mod.MemberCommissionExamGraphics):
        list_tab_name = [{'id_working': 'ФИО',
                          'id_std_role': 'Действие'}]
        return self.order, list_tab_name

    def get_data_list(self=work_mod.MemberCommissionExamGraphics):
        data = []
        list_member = self.query. \
            filter_by(access_status=current_user.access_user). \
            limit(self.in_page). \
            offset(self.page * self.in_page).all()
        count = self.query.filter_by(access_status=current_user.access_user).count()
        for item in list_member:
            working = work_mod.Working.query.filter_by(id=item.id_working).first()
            role = work_mod.STDRoleListCommissionExam.query.filter_by(id=item.id_std_role).first()
            data.append({'id': item.id,
                         'id_working': working.fio,
                         'id_std_role': role.role_list})
        return self.order, data, count

    def get_to_add(self=work_mod.MemberCommissionExamGraphics):
        list_tab_name = [{'id_working': 'Работник',
                          'id_std_role': 'Действие'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_working': 'dropField',
                       'id_std_role': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='MemberCommissionExamGraphics')
        data = [{'id': -1,
                 'id_working': '',
                 'id_std_role': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def new_records(self=work_mod.MemberCommissionExamGraphics):
        valid = {}
        valid.update({'valid': True})
        select = work_mod.MemberCommissionExamGraphics.query. \
            filter(and_(work_mod.MemberCommissionExamGraphics.access_status == current_user.access_user,
                        work_mod.MemberCommissionExamGraphics.id_std_role == self.id_std_role)).count()
        if select > 0:
            valid.update({'id_std_role': 'Роль уже назначена'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=work_mod.MemberCommissionExamGraphics, id_edit=None):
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

    def edit_record(self=work_mod.MemberCommissionExamGraphics):
        item = []
        valid = {'valid': True}
        select = work_mod.MemberCommissionExamGraphics.query.\
            filter(and_(work_mod.MemberCommissionExamGraphics.id_working == self.id_working,
                        work_mod.MemberCommissionExamGraphics.access_status == current_user.access_user)).count()
        if select > 1:
            valid.update({'id_working': 'Работник уже назначен'})
            valid.update({'valid': False})
        select = work_mod.MemberCommissionExamGraphics.query.\
            filter(and_(work_mod.MemberCommissionExamGraphics.id_std_role == self.id_std_role,
                        work_mod.MemberCommissionExamGraphics.access_status == current_user.access_user)).count()
        if select > 1:
            valid.update({'id_std_role': 'Роль уже занята'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


class ActionSTDRoleListCommissionExam(work_mod.STDRoleListCommissionExam):
    def get_role(self=work_mod.STDRoleListCommissionExam, id_item=None):
        role = ''
        if self.query.filter_by(id=id_item).first():
            std_type = self.query.filter_by(id=id_item).first()
            if std_type:
                role = std_type.role_list
        return role

    def add_std_role(self=work_mod.STDRoleListCommissionExam):
        item = []
        field = ({'name': 'role_list', 'item': self.role_list, 'type': 'string', 'min_len': 1,
                  'max_len': 12})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDRoleListCommissionExam.query. \
            filter_by(role_list=self.role_list).count()
        if select > 0:
            valid.update({'item': 'Данная роль уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionWorkingPosition(work_mod.WorkingPosition):
    def get_head_name(self=work_mod.WorkingPosition, id_working=None):
        if id_working:
            select_working = work_mod.Working.query.filter_by(id=id_working).first()
            show_working = select_working.fio
            list_tab_name = [{'id_all_position': 'Совмещения для ' + show_working,
                              'exam_date': 'Экзамен',
                              'id_type_commission': 'Комиссия'}]
        else:
            list_tab_name = [{'id_all_position': 'Совмещаемая профессия',
                              'exam_date': 'Экзамен',
                              'id_type_commission': 'Комиссия'}]
        return self.order, list_tab_name

    def get_data_list(self=work_mod.WorkingPosition, id_working=None):
        data = []
        select_working_pos = self.query.filter(self.id_working == id_working).all()
        count = self.query.filter(self.id_working == id_working).count()
        for position in select_working_pos:
            select_pos = div_mod.AllPosition.query.get(position.id_all_position)

            if position.exam_date:
                exam_date = datetime.datetime.strptime(str(position.exam_date), '%Y-%m-%d').date()
                exam_date_show = exam_date.strftime("%d.%m.%Y")
            else:
                exam_date_show = ''
            if work_mod.STDTypeExamCommission.query.get(position.id_type_commission):
                type_exam_commission = work_mod.STDTypeExamCommission.query.get(position.id_type_commission)
                show_commission = type_exam_commission.type_commission
            else:
                show_commission = ''
            data.append({'id': position.id,
                         'id_all_position': select_pos.position,
                         'exam_date': exam_date_show,
                         'id_type_commission': show_commission})
        return self.order, data, count

    def get_to_edit(self=work_mod.WorkingPosition, id_edit=None):
        def_drop = []
        drop_field = []
        select_working_pos = self.query.get(id_edit)
        list_tab_name = [{'exam_date': 'Дата экзамена',
                          'id_type_commission': 'Комиссия'}]
        # type of field: inputField, checkField, dropField, dropMaster, dropSlave, dateField, intField, floatField
        type_field = [{'exam_date': 'dateField',
                       'id_type_commission': 'dropField'}]
        drop_field = drop.generate_drop(table_name='WorkingPosition')
        if div_mod.AllPosition.query.get(select_working_pos.id_all_position):
            select_pos = div_mod.AllPosition.query.get(select_working_pos.id_all_position)
            name_pos = select_pos.position
        else:
            name_pos = 'нет в списке'
        data = [{'id': select_working_pos.id,
                 'exam_date': select_working_pos.exam_date,
                 'id_type_commission': select_working_pos.id_type_commission}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop, name_pos

    def edit_record(self=work_mod.WorkingPosition):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]

    def get_to_add(self=work_mod.WorkingPosition, id_master=None):
        def_drop = []
        list_tab_name = [{'id_all_position': 'Совмещаемая профессия'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'id_all_position': 'checkList'}]
        check_list = drop.generate_check_list('combine_position_working', id_master)
        data = [{'id': -1,
                 'id_all_position': ''}]
        return self.order, data, list_tab_name, type_field, check_list, def_drop

    def valid(self=work_mod.WorkingPosition):
        valid = {}
        valid.update({'valid': True})
        return [{'valid': valid}]


class ActionSTDTypeExamCommission(work_mod.STDTypeExamCommission):
    def get_commission(self=work_mod.STDTypeExamCommission, id_item=None):
        commission = ''
        if id_item:
            std_commission = self.query.get(id_item)
            if std_commission:
                commission = std_commission.type_commission
        return commission

    def add_type_exam_commission(self=work_mod.STDTypeExamCommission):
        item = []
        respon = []
        field = ({'name': 'type_commission', 'item': self.type_commission, 'type': 'string', 'min_len': 1,
                  'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDTypeExamCommission.query.filter_by(type_commission=self.type_commission).count()
        if select > 0:
            valid.update({'type_commission': 'Уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDGender(work_mod.STDGender):
    def get_gender(self=work_mod.STDGender, id_item=None):
        gender = ''
        if id_item:
            std_gender = self.query.filter_by(id=id_item).first()
            if std_gender:
                gender = std_gender.gender
        return gender

    def add_stdgender(self=work_mod.STDGender):
        item = []
        respon = []
        field = ({'name': 'gender', 'item': self.gender, 'type': 'string', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDGender.query.filter_by(gender=self.gender).count()
        if select > 0:
            valid.update({'gender': 'Уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDElectric(work_mod.STDElectric):
    def get_electric(self=work_mod.STDElectric, id_item=None):
        electric = None
        if id_item:
            std_electric = self.query.filter_by(id=id_item).first()
            if std_electric:
                electric = std_electric.electric
        return electric

    def add_stdelectric(self=work_mod.STDElectric):
        item = []
        respon = []
        field = ({'name': 'electric', 'item': self.electric, 'type': 'string', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDElectric.query.filter_by(electric=self.electric).count()
        if select > 0:
            valid.update({'electric': 'Группа уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDRating(work_mod.STDRating):
    def get_rating(self=work_mod.STDRating, id_item=None):
        rating = None
        if id_item:
            std_rating = self.query.filter_by(id=id_item).first()
            if std_rating:
                rating = std_rating.rating
        return rating

    def add_stdrating(self=work_mod.STDRating):
        item = []
        respon = []
        field = ({'name': 'rating', 'item': self.rating, 'type': 'string', 'min_len': 1, 'max_len': 8})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDRating.query.filter_by(rating=self.rating).count()
        if select > 0:
            valid.update({'rating': 'Разряд уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDClothes(work_mod.STDClothes):
    def get_clothes(self=work_mod.STDClothes, id_item=None):
        size_clothes = ''
        if id_item:
            std_clothes = self.query.filter_by(id=id_item).first()
            if std_clothes:
                size_clothes = std_clothes.size_clothes
        return size_clothes

    def add_stdclothes(self):
        item = []
        respon = []
        field = ({'name': 'size_clothes', 'item': self.size_clothes, 'type': 'string', 'min_len': 6, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDClothes.query.filter_by(size_clothes=self.size_clothes).count()
        if select > 0:
            valid.update({'size_clothes': 'Размер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDFootwear(work_mod.STDFootwear):
    def get_footwear(self=work_mod.STDFootwear, id_item=None):
        size_footwear = ''
        if id_item:
            std_footwear = self.query.filter_by(id=id_item).first()
            if std_footwear:
                size_footwear = std_footwear.size_footwear
        return size_footwear

    def add_stdfootwear(self):
        item = []
        respon = []
        field = ({'name': 'size_footwear', 'item': self.size_footwear, 'type': 'string', 'min_len': 2, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDFootwear.query.filter_by(size_footwear=self.size_footwear).count()
        if select > 0:
            valid.update({'size_footwear': 'Размер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDHead(work_mod.STDHead):
    def get_head(self=work_mod.STDHead, id_item=None):
        size_head = ''
        if id_item:
            std_head = self.query.filter_by(id=id_item).first()
            if std_head:
                size_head = std_head.size_head
        return size_head

    def add_stdhead(self):
        item = []
        respon = []
        field = ({'name': 'size_head', 'item': self.size_head, 'type': 'string', 'min_len': 2, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDHead.query.filter_by(size_head=self.size_head).count()
        if select > 0:
            valid.update({'size_head': 'Размер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDGasMask(work_mod.STDGasMask):
    def get_gas_mask(self=work_mod.STDGasMask, id_item=None):
        size_gas_mask = ''
        if id_item:
            std_gas_mask = self.query.filter_by(id=id_item).first()
            if std_gas_mask:
                size_gas_mask = std_gas_mask.size_gas_mask
        return size_gas_mask

    def add_stdgasMask(self):
        item = []
        respon = []
        field = ({'name': 'size_gas_mask', 'item': self.size_gas_mask, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDGasMask.query.filter_by(size_gas_mask=self.size_gas_mask).count()
        if select > 0:
            valid.update({'size_gas_mask': 'Размер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDMask(work_mod.STDMask):
    def get_mask(self=work_mod.STDMask, id_item=None):
        size_mask = ''
        if id_item:
            std_mask = self.query.filter_by(id=id_item).first()
            if std_mask:
                size_mask = std_mask.size_mask
        return size_mask

    def add_stdmask(self):
        item = []
        respon = []
        field = ({'name': 'size_mask', 'item': self.size_mask, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDMask.query.filter_by(size_mask=self.size_mask).count()
        if select > 0:
            valid.update({'size_mask': 'Размер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDMittens(work_mod.STDMittens):
    def get_mittens(self=work_mod.STDMittens, id_item=None):
        size_mittens = ''
        if id_item:
            std_mittens = self.query.filter_by(id=id_item).first()
            if std_mittens:
                size_mittens = std_mittens.size_mittens
        return size_mittens

    def add_stdmittens(self):
        item = []
        respon = []
        field = ({'name': 'size_mittens', 'item': self.size_mittens, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDMittens.query.filter_by(size_mittens=self.size_mittens).count()
        if select > 0:
            valid.update({'size_mittens': 'Размер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDGloves(work_mod.STDGloves):
    def get_gloves(self=work_mod.STDGloves, id_item=None):
        size_gloves = ''
        if id_item:
            std_gloves = self.query.filter_by(id=id_item).first()
            if std_gloves:
                size_gloves = std_gloves.size_gloves
        return size_gloves

    def add_stdgloves(self):
        item = []
        respon = []
        field = ({'name': 'size_gloves', 'item': self.size_gloves, 'type': 'string', 'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = work_mod.STDGloves.query.filter_by(size_gloves=self.size_gloves).count()
        if select > 0:
            valid.update({'size_gloves': 'Размер уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
