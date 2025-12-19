from app import db
from flask_login import current_user
from sqlalchemy import or_, and_

from models.group_siz_models import GroupSiz, AllSiz, SizInGroup
import models.downloads_models as down_mod
import models.working_models as work_mod
import models.division_models as div_mod
import logic_models.working_logic as work_log
import models.group_siz_models as siz_mod
from procedure.validation import validation
import procedure.construct_drop as drop


class ActionLinkDownloads(down_mod.LinkDownloads):
    def get_link_file(self=down_mod.LinkDownloads, id_file=None):
        if id_file:
            select = down_mod.LinkDownloads.query.filter_by(id=int(id_file)).first()
            link_file = select.href_file
            return link_file
        return None

    def get_head_name(self=down_mod.LinkDownloads):
        order = ['id', 'name_file', 'href_file', 'date_create', 'description', 'access_status']
        list_tab_name = []
        if current_user.status_user == 'root':
            list_tab_name.append({'name_file': 'Файл'})
            list_tab_name.append({'date_create': 'Дата создания'})
            list_tab_name.append({'description': 'Описание'})
            list_tab_name.append({'access_status': 'Доступ'})
        else:
            list_tab_name.append({'name_file': 'Файл'})
            list_tab_name.append({'date_create': 'Дата создания'})
            list_tab_name.append({'description': 'Описание'})
        return list_tab_name, order

    def get_data_list(self=down_mod.LinkDownloads):
        order = ['id', 'name_file', 'date_create', 'description', 'access_status']
        data = []
        if current_user.status_user == 'root':
            count = self.query.count()
            select = self.query.limit(self.in_page).offset(self.page * self.in_page).all()
            for item in select:
                data.append({'id': item.id,
                             'name_file': item.name_file,
                             'date_create': item.date_create.strftime("%d.%m.%Y"),
                             'description': item.description,
                             'access_status': item.access_status})
        else:
            select = self.query. \
                order_by(self.date_create.asc()).filter(or_(self.access_status == current_user.access_user,
                                                            self.access_status == 'all')).\
                limit(self.in_page).offset(self.page * self.in_page)
            count = self.query. \
                filter(or_(self.access_status == current_user.access_user, self.access_status == 'all')).count()
            for item in select:
                data.append({'id': item.id,
                             'name_file': item.name_file,
                             'date_create': item.date_create.strftime("%d.%m.%Y"),
                             'description': item.description})
        return data, order, count
