from app import db
import datetime
from flask_login import current_user
from sqlalchemy import or_, and_

import models.examination_working_model as exam_mod
import models.division_models as div_mod
import models.subject_models as subj_mod
import models.working_models as work_mod
import models.programme_learning_models as prog_mod
import logic_models.working_logic as work_log
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionExaminationWorking(exam_mod.ExaminationWorking):
    def get_head_name(self=exam_mod.ExaminationWorking):
        return self.order, self.list_tab_name

    def get_data_list(self=exam_mod.ExaminationWorking):
        data = []
        count = self.query.filter_by(access_status=current_user.access_user).count()
        select = self.query.order_by(self.fio.asc()).filter_by(access_status=current_user.access_user). \
            limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            if item.date_examination:
                exam_date = datetime.datetime.strptime(str(item.date_examination), '%Y-%m-%d').date()
                exam_date_to_show = exam_date.strftime("%d.%m.%Y")
            else:
                exam_date_to_show = item.date_examination
            data.append({'id': item.id,
                         'fio': item.fio,
                         'protocol_number': item.protocol_number,
                         'date_examination': exam_date_to_show,
                         'approved_commission': item.approved_commission,
                         'position': item.position,
                         'name_programme': item.name_programme,
                         'pos_type': item.pos_type,
                         'time_in_programme': str(item.time_in_programme),
                         'approved_programme': item.approved_programme,
                         'result_exam': item.result_exam,
                         'type_exam': item.type_exam})
        return self.order, data, count

    def get_to_add(self=exam_mod.ExaminationWorking):
        def_drop = []
        fio_list = []
        order = ['id',
                 'date_examination',
                 'fio']
        meaning = div_mod.STDMeaningPos.query.filter_by(meaning='Рабочий').first()
        select_position_working = work_mod.WorkingPosition.query. \
            order_by(work_mod.WorkingPosition.exam_date.asc()). \
            join(div_mod.Division, div_mod.Division.access_status == current_user.access_user). \
            join(div_mod.AllPosition, div_mod.AllPosition.id_meaning_pos == meaning.id). \
            join(div_mod.DivPosition, and_(div_mod.DivPosition.id_division == div_mod.Division.id,
                                           div_mod.DivPosition.id_position == div_mod.AllPosition.id)). \
            join(work_mod.Working, work_mod.Working.id_division == div_mod.DivPosition.id_division). \
            join(work_mod.STDTypeExamCommission, or_(work_mod.STDTypeExamCommission.type_commission == 'объект',
                                                     work_mod.STDTypeExamCommission.type_commission == 'объект+филиал')). \
            filter(and_(work_mod.WorkingPosition.id_working == work_mod.Working.id,
                        work_mod.WorkingPosition.id_type_commission == work_mod.STDTypeExamCommission.id)).all()
        for item in select_position_working:
            select_work = work_mod.Working.query.get(item.id_working)
            select_position = div_mod.AllPosition.query.get(item.id_all_position)
            check_one = (
            {'false': select_work.fio + ' ' + str(item.exam_date) + ' ' + ' (' + select_position.position + ') '})
            fio_list.append({item.id: check_one})
        data = [{'id': -1,
                 'fio': fio_list,
                 'date_examination': datetime.datetime.now()}]
        list_tab_name = [{'fio': 'ФИО',
                          'type_commission': 'Комиссия',
                          'date_examination': 'Дата'}]
        return order, data, list_tab_name, self.type_field, fio_list, def_drop

    def new_records(self=exam_mod.ExaminationWorking, data=None, checklist=None):
        response = []
        # for key, value in checklist.items():
        #     item_work_position = work_mod.WorkingPosition.query.get(key)
        key_list = list(checklist.keys())
        # select_work_position = work_mod.WorkingPosition.query.filter(work_mod.WorkingPosition.id.in_(keysList)).all()
        select_all_position = div_mod.AllPosition.query. \
            join(work_mod.WorkingPosition, work_mod.WorkingPosition.id.in_(key_list)). \
            filter(div_mod.AllPosition.id == work_mod.WorkingPosition.id_all_position). \
            distinct()
        num_protocol = 0
        date_exam = datetime.datetime.strptime(data['date_examination'], '%Y-%m-%d')
        date_exam_to_base = datetime.datetime.strptime(data['date_examination'], '%Y-%m-%d').strftime('%m.%d.%Y')
        for item_position in select_all_position:
            select_work_position = work_mod.WorkingPosition.query.\
                filter(and_(work_mod.WorkingPosition.id.in_(key_list),
                            work_mod.WorkingPosition.id_all_position == item_position.id)).\
                all()
            num_protocol += 1
            for item_work_position in select_work_position:
                select_work = work_mod.Working.query.get(item_work_position.id_working)
                work_position = div_mod.AllPosition.query.get(item_work_position.id_all_position)
                show_protocol_number = date_exam.strftime("%d.%m.%Y").replace(".", "-") + '/0' + str(num_protocol)
                type_commission = work_mod.STDTypeExamCommission.query.get(item_work_position.id_type_commission)
                if type_commission.type_commission == 'объект' or type_commission.type_commission == 'объект+филиал':
                    type_commission = work_mod.STDTypeExamCommission.query.\
                        filter(work_mod.STDTypeExamCommission.type_commission == 'объект').\
                        first()
                    select_commission = exam_mod.EditMemberCommissionExamination.query.\
                        filter(and_(exam_mod.EditMemberCommissionExamination.id_std_type_commission_exam == type_commission.id,
                                    exam_mod.EditMemberCommissionExamination.access_status == current_user.access_user)).\
                        first()
                    show_approved_commission = select_commission.writ_date
                    position_work = work_log.ActionWorking.get_position_working(select_work, type_position='Основная')
                    show_position_work = position_work.position
                    division_work = div_mod.Division.query.get(select_work.id_division)
                    show_division_work = division_work.division
                    select_type_programme = prog_mod.STDTypeProgramme.query.\
                        filter(prog_mod.STDTypeProgramme.type_programme == 'Обучение').\
                        first()
                    select_type_position = div_mod.STDPosType.query.get(work_position.id_position_type)
                    select_div_pos = div_mod.DivPosition.query.\
                        filter(and_(div_mod.DivPosition.id_position == work_position.id,
                                    div_mod.DivPosition.id_division == select_work.id_division)).\
                        first()
                    select_kind = prog_mod.STDKindProgramme.query.\
                        filter(prog_mod.STDKindProgramme.kind_programme == select_type_position.pos_type).\
                        first()
                    select_programme = prog_mod.ProgrammeLearning.query.\
                        join(prog_mod.ListPositionInProgramme,
                             prog_mod.ListPositionInProgramme.id_div_position == select_div_pos.id).\
                        filter(prog_mod.ProgrammeLearning.id == prog_mod.ListPositionInProgramme.id_programme_learning).\
                        first()
                    show_time = 0
                    theme_in_programme = prog_mod.ThemeInProgramme.query.\
                        filter(prog_mod.ThemeInProgramme.id_programme_learning == select_programme.id).\
                        all()
                    for item_theme in theme_in_programme:
                        show_time += item_theme.time_in_theme
                    exam_work = exam_mod.ExaminationWorking(fio=select_work.fio,
                                                            protocol_number=show_protocol_number,
                                                            approved_commission=show_approved_commission,
                                                            date_examination=date_exam_to_base,
                                                            position=show_position_work,
                                                            division=show_division_work,
                                                            name_programme=select_programme.name_programme,
                                                            pos_type=select_type_position.pos_type,
                                                            time_in_programme=show_time,
                                                            approved_programme='Утверждена',
                                                            result_exam='Удовлетворительно',
                                                            type_exam='Очередная',
                                                            access_status=current_user.access_user)
                    db.session.add(exam_work)
                    db.session.commit()
                    print(exam_work.id)

                if type_commission.type_commission == 'объект+филиал':
                    pass
        db.session.commit()
        # response = ActionExaminationWorking.add_record_valid(exam_work)

        valid = {}
        valid.update({'valid': True})
        response.append({'valid': valid})
        return response

    def add_record_valid(self=exam_mod.ExaminationWorking):
        item = []
        respon = []
        field = ({'name': 'writ_date', 'item': self.writ_date, 'type': 'string', 'min_len': 3,
                  'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionMemberCommissionExamination(exam_mod.MemberCommissionExamination):
    def get_head_name(self=exam_mod.MemberCommissionExamination):
        return self.order, self.list_tab_name

    def get_data_list(self=exam_mod.MemberCommissionExamination, id_div=None):
        data = []
        count = self.query.filter_by(id_examination_working=id_div).count()
        select = self.query.order_by(self.id_std_role_commission_exam.asc()).filter_by(id_examination_working=id_div). \
            limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            if item.id_std_role_commission_exam:
                select_role = exam_mod.STDRoleCommissionExamination.query.get(item.id_std_role_commission_exam).first()
                role_show = select_role.id_std_role_commission_exam
            else:
                role_show = item.test_date
            data.append({'id': item.id,
                         'fio': item.fio,
                         'position': item.position,
                         'id_std_role_commission_exam': role_show})
        return self.order, data, count


class ActionEditMemberCommissionExaminationInner(exam_mod.EditMemberCommissionExamination):
    def get_head_name(self=exam_mod.EditMemberCommissionExamination):
        return self.order, self.list_tab_name

    def get_data_list(self=exam_mod.EditMemberCommissionExamination):
        data = []
        select_object = work_mod.STDTypeExamCommission.query.filter_by(type_commission='объект').first()
        count = self.query.filter(and_(self.access_status == current_user.access_user,
                                       self.id_std_type_commission_exam == select_object.id)). \
            count()
        select = self.query. \
            filter(and_(self.access_status == current_user.access_user,
                        self.id_std_type_commission_exam == select_object.id)). \
            order_by(self.id_std_role_commission_exam.asc()). \
            limit(self.in_page).offset(self.page * self.in_page). \
            all()
        for item in select:
            if item.id_std_role_commission_exam:
                select_role = exam_mod.STDRoleCommissionExamination.query.get(item.id_std_role_commission_exam)
                role_show = select_role.std_role
            else:
                role_show = item.id_std_role_commission_exam
            show_fio = work_mod.Working.query.get(item.id_working)
            data.append({'id': item.id,
                         'writ_date': item.writ_date,
                         'id_working': show_fio.fio,
                         'id_std_role_commission_exam': role_show})
        return self.order, data, count

    def get_to_add(self=exam_mod.EditMemberCommissionExamination):
        list_tab_name = [{'writ_date': 'Приказ о назначении комиссии',
                          'id_working': 'Председатель комиссии',
                          'id_std_role_commission_exam': 'члены комиссии'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        check_list = drop.generate_check_list('EditMemberCommissionExaminationInner')
        drop_field, def_drop = drop.generate_drop('EditMemberCommissionExamination')
        data = [{'id': -1,
                 'writ_date': '',
                 'id_working': '',
                 'id_std_role_commission_exam': ''}]
        return self.order, data, list_tab_name, self.type_field, check_list, drop_field, def_drop

    def add_member_comission(self=exam_mod.EditMemberCommissionExamination):
        item = []
        respon = []
        field = ({'name': 'writ_date', 'item': self.writ_date, 'type': 'string', 'min_len': 3,
                  'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionEditMemberCommissionExaminationOuter(exam_mod.EditMemberCommissionExamination):
    def get_head_name(self=exam_mod.EditMemberCommissionExamination):
        return self.order, self.list_tab_name

    def get_data_list(self=exam_mod.EditMemberCommissionExamination):
        data = []
        select_object = work_mod.STDTypeExamCommission.query.filter_by(type_commission='филиал').first()
        count = self.query.filter(and_(self.access_status == current_user.access_user,
                                       self.id_std_type_commission_exam == select_object.id)).count()
        select = self.query. \
            filter(and_(self.access_status == current_user.access_user,
                        self.id_std_type_commission_exam == select_object.id)). \
            order_by(self.id_std_role_commission_exam.asc()). \
            limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            if item.id_std_role_commission_exam:
                select_role = exam_mod.STDRoleCommissionExamination.query.get(item.id_std_role_commission_exam)
                role_show = select_role.std_role
            else:
                role_show = item.id_std_role_commission_exam
            show_fio = work_mod.Working.query.get(item.id_working)
            data.append({'id': item.id,
                         'writ_date': item.writ_date,
                         'id_working': show_fio.fio,
                         'id_std_role_commission_exam': role_show})
        return self.order, data, count

    def get_to_add(self=exam_mod.EditMemberCommissionExamination):
        list_tab_name = [{'writ_date': 'Приказ о назначении комиссии',
                          'id_working': 'Председатель комиссии',
                          'id_std_role_commission_exam': 'члены комиссии'}]
        # type of field: inputField, intField, floatField, checkList, dropField, dateField
        check_list = drop.generate_check_list('EditMemberCommissionExaminationOuter')
        drop_field, def_drop = drop.generate_drop('EditMemberCommissionExamination')
        data = [{'id': -1,
                 'writ_date': '',
                 'id_working': '',
                 'id_std_role_commission_exam': ''}]
        return self.order, data, list_tab_name, self.type_field, check_list, drop_field, def_drop

    def add_member_comission(self=exam_mod.EditMemberCommissionExamination):
        item = []
        respon = []
        field = ({'name': 'writ_date', 'item': self.writ_date, 'type': 'string', 'min_len': 3,
                  'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionSTDRole(exam_mod.STDRoleCommissionExamination):
    def add_std_role(self=exam_mod.STDRoleCommissionExamination):
        item = []
        respon = []
        field = ({'name': 'std_role', 'item': self.std_role, 'type': 'string', 'min_len': 3, 'max_len': 48})
        item.append({'field': field})
        valid = validation(item)
        select = exam_mod.STDRoleCommissionExamination.query.filter_by(std_role=self.std_role).count()
        if select > 0:
            valid.update({'item': 'Роль уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
