from flask_login import current_user
from sqlalchemy import or_, and_
from datetime import date

from app import db
import models.in_ikar_models as ikar_mod
import models.working_models as work_mod
import models.division_models as div_mod
import logic_models.working_logic as work_log
import models.group_siz_models as siz_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionInIkar(ikar_mod.InIkar):
    def get_head_name(self=ikar_mod.InIkar, id_working=None):
        if id_working:
            select_working = work_mod.Working.query.filter_by(id=id_working).first()
            show_working = select_working.fio
            list_tab_name = [{'personnel_number': 'Табель',
                              'on_filtered': 'Распознано',
                              'id_certificate': 'Сертификат',
                              'siz_name_ikar': 'СИЗ из ИКАР ' + show_working,
                              'id_all_siz': 'Наименование стандартного СИЗ',
                              'result_neural': 'Уверенность',
                              'quantity_ikar': 'Колич.',
                              'date_is_used_ikar': 'Дата выдачи'}]
        else:
            list_tab_name = [{'personnel_number': 'Табель',
                              'on_filtered': 'Распознано',
                              'id_certificate': 'Сертификат',
                              'siz_name_ikar': 'Наименование СИЗ из ИКАР',
                              'id_all_siz': 'Наименование стандартного СИЗ',
                              'result_neural': 'Уверенность',
                              'quantity_ikar': 'Колич.',
                              'date_is_used_ikar': 'Дата выдачи'}]
        return self.order, list_tab_name

    def add_in_ikar(self=ikar_mod.InIkar):
        pass

    def get_data_list(self=ikar_mod.InIkar, id_master=None):
        data = []
        select = work_mod.Working.query.filter_by(id=int(id_master)).first()
        tab_num = select.personnel_number
        select = self.query.filter_by(personnel_number=tab_num).limit(self.in_page).\
            offset(self.page * self.in_page).all()
        count = self.query.filter_by(personnel_number=tab_num).count()
        if select is not None:
            for item in select:
                if ikar_mod.Certificate.query.filter_by(id_all_siz=item.id_all_siz).first():
                    base_certificate = ikar_mod.Certificate.query.filter_by(id_all_siz=item.id_all_siz).first()
                    if base_certificate.date_begin < date.today() < base_certificate.date_end:
                        certificate = base_certificate.certificate
                    else:
                        certificate = None
                else:
                    certificate = None
                if siz_mod.AllSiz.query.filter_by(id=item.id_all_siz).first():
                    all_siz = siz_mod.AllSiz.query.filter_by(id=item.id_all_siz).first()
                    siz_name = '(' + work_log.ActionSTDGender.get_gender(id_item=all_siz.id_gender_siz)+') ' +\
                               all_siz.siz_name + ' (ОТТ: "' + all_siz.ott+'")'
                else:
                    siz_name = None
                data.append({'id': item.id,
                             'personnel_number': item.personnel_number,
                             'on_filtered': item.on_filtered,
                             'id_certificate': certificate,
                             'id_all_siz': siz_name,
                             'result_neural': item.result_neural,
                             'siz_name_ikar': item.siz_name_ikar,
                             'quantity_ikar': item.quantity_ikar,
                             'date_is_used_ikar': item.date_is_used_ikar.strftime("%d.%m.%Y")})
        return self.order, data, count

    def get_to_edit(self=ikar_mod.InIkar, id_edit=None):
        list_tab_name = [{'siz_name_ikar': 'наименование СИЗ в ИКАР',
                          'id_all_siz': 'Стандартное СИЗ'}]
        # type of field: inputField, checkList, dropField, dateField, intField
        type_field = [{'siz_name_ikar': 'inputField',
                       'id_all_siz': 'dropField'}]
        drop_field, def_drop = drop.generate_drop(table_name='GetAllSIZIkar', id_edit=int(id_edit))
        select_ikar_item = ikar_mod.InIkar.query.get(int(id_edit))
        if siz_mod.AllSiz.query.get(select_ikar_item.id_all_siz):
            select_siz = siz_mod.AllSiz.query.get(select_ikar_item.id_all_siz)
            show_siz = select_siz.id
        else:
            show_siz = 'None'
        data = [{'id': select_ikar_item.id,
                 'siz_name_ikar': select_ikar_item.siz_name_ikar,
                 'id_all_siz': show_siz}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_records(self=ikar_mod.InIkar):
        item = []
        respon = []
        field = ({'name': 'siz_name_ikar', 'item': self.siz_name_ikar, 'type': 'string', 'min_len': 4, 'max_len': 500})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.commit()
        respon.append({'valid': valid})
        return respon


class ActionWorkingIkar(work_mod.Working):
    def get_head_name(self=work_mod.Working):
        list_tab_name = [{'fio': 'ФИО',
                          'id_position': 'Должность'}]
        return self.order, list_tab_name

    def get_data_list(self=work_mod.Working):
        data = []

        if current_user.status_user == 'root':
            select = self.query.order_by(self.fio.asc()).limit(self.in_page).offset(self.page * self.in_page).all()
            count = self.query.count()
            for working in select:
                position = work_log.ActionWorking.get_position_working(working, type_position='Основная')
                if position:
                    data.append({'id': working.id,
                                 'fio': working.fio,
                                 'id_position': position.position})
                else:
                    data.append({'id': working.id,
                                 'fio': working.fio,
                                 'id_position': 'Не назначено'})
        else:
            access = current_user.access_user
            records = work_mod.Working.query.\
                join(div_mod.Division, work_mod.Working.id_division == div_mod.Division.id).\
                filter(or_(div_mod.Division.access_status == access, div_mod.Division.access_status == 'all'))
            select = records.order_by(work_mod.Working.fio.asc()).limit(work_mod.Working.in_page).\
                offset(work_mod.Working.page * work_mod.Working.in_page).all()
            count = records.count()
            for working in select:
                position = work_log.ActionWorking.get_position_working(working, type_position='Основная')
                if position:
                    data.append({'id': working.id,
                                 'fio': working.fio,
                                 'id_position': position.position})
                else:
                    data.append({'id': working.id,
                                 'fio': working.fio,
                                 'id_position': 'Не назначено'})
        return self.order, data, count


class ActionSizInGroupIkar(siz_mod.SizInGroup):
    def get_head_name(self=siz_mod.SizInGroup, id_working=None):
        if id_working:
            select_working = work_mod.Working.query.filter_by(id=id_working).first()
            show_working = select_working.fio
            list_tab_name = [{'order_get': 'Основание',
                              'paragraph': '№ пункта',
                              'id_siz': 'СИЗ для ' + show_working,
                              'quantity': 'Колич.',
                              'term': 'Срок'}]
        else:
            list_tab_name = [{'order_get': 'Основание',
                              'paragraph': '№ пункта',
                              'id_siz': 'Наименование СИЗ',
                              'quantity': 'Колич.',
                              'term': 'Срок'}]
        return self.order, list_tab_name

    def get_data_list(self=siz_mod.SizInGroup, id_group=None):
        data = []
        count = self.query.filter_by(id_group_siz=id_group).count()
        select = siz_mod.AllSiz.query.order_by(siz_mod.AllSiz.id_season.asc()).\
            join(siz_mod.SizInGroup, siz_mod.AllSiz.id == siz_mod.SizInGroup.id_siz).\
            filter(siz_mod.SizInGroup.id_group_siz == id_group).\
            limit(self.in_page).offset(self.page * self.in_page).all()
        for item in select:
            siz_in_group = siz_mod.SizInGroup.query.\
                filter(and_(siz_mod.SizInGroup.id_siz == item.id, siz_mod.SizInGroup.id_group_siz == id_group)).first()
            data.append({'id': siz_in_group.id,
                         'order_get': siz_in_group.order_get,
                         'paragraph': siz_in_group.paragraph,
                         'id_siz': '(' + work_log.ActionSTDGender.get_gender(id_item=item.id_gender_siz)+') ' +
                                   item.siz_name + ' (ОТТ: "' + item.ott+'")',
                         'quantity': siz_in_group.quantity,
                         'term': siz_in_group.term})
        return self.order, data, count
