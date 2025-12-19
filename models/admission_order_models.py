from app import db


class STDAdmissionOrder(db.Model):
    __tablename__ = "STDAdmissionOrder"
    id = db.Column(db.Integer, primary_key=True)
    name_order = db.Column(db.String(250), unique=False, nullable=True)
    id_enumeration_workings = db.Column(db.Integer, db.ForeignKey('STDEnumerationWork.id', ondelete='CASCADE'))

    order = ['id', 'name_order', 'id_enumeration_workings']
    list_tab_name = [{'name_order': 'Наименование стандартного наряда',
                      'id_enumeration_workings': 'На основе базового наряда'}]

    in_page = 50
    page = 0

    def __init__(self, name_order=None, id_enumeration_workings=None):
        self.name_order = name_order
        self.id_enumeration_workings = id_enumeration_workings

    def __repr__(self):
        return "<STDAdmissionOrder(name_order='%s', id_enumeration_workings='%s')" % (self.name_order,
                                                                                      self.id_enumeration_workings)


class STDEnumerationWork(db.Model):
    __tablename__ = "STDEnumerationWork"
    id = db.Column(db.Integer, primary_key=True)
    name_work = db.Column(db.String(250), unique=False, nullable=True)
    id_type_order = db.Column(db.Integer, db.ForeignKey('STDTypeOrder.id', ondelete='CASCADE'))

    order = ['id', 'name_work', 'id_type_order']
    list_tab_name = [{'name_work': 'Наименование базового наряда',
                      'id_type_order': 'Тип работ'}]

    in_page = 50
    page = 0

    def __init__(self, name_work=None, id_type_order=None):
        self.name_work = name_work
        self.id_type_order = id_type_order

    def __repr__(self):
        return "<STDEnumerationWork(name_work='%s', id_type_order='%s')" % (self.name_work, self.id_type_order)


class MemberCommissionOrder(db.Model):
    __tablename__ = "MemberCommissionOrder"
    id = db.Column(db.Integer, primary_key=True)
    id_enumeration_work = db.Column(db.Integer, db.ForeignKey('STDEnumerationWork.id', ondelete='CASCADE'))
    id_member = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_role = db.Column(db.Integer, db.ForeignKey('STDRoleCommissionOrder.id', ondelete='CASCADE'))
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'id_enumeration_work',
             'id_member',
             'id_role',
             'access_status']
    list_tab_name = [{'id_enumeration_work': 'Вид работ',
                      'id_member': 'Работник',
                      'id_role': 'Роль работника'}]

    def __init__(self, id_enumeration_work=None, id_member=None, id_role=None, access_status=None):
        self.id_enumeration_work = id_enumeration_work
        self.id_member = id_member
        self.id_role = id_role
        self.access_status = access_status

    def __repr__(self):
        return "<MemberCommissionOrder(id_member='%s', id_role='%s')>" % (self.id_member,
                                                                          self.id_role)


class STDRoleCommissionOrder(db.Model):
    __tablename__ = "STDRoleCommissionOrder"
    id = db.Column(db.Integer, primary_key=True)
    std_role = db.Column(db.String(48), unique=True, nullable=False)

    def __init__(self, std_role):
        self.std_role = std_role

    def __repr__(self):
        return "<STDRoleCommissionOrder(std_role='%s')>" % self.std_role


class STDTypeOrder(db.Model):
    __tablename__ = "STDTypeOrder"
    id = db.Column(db.Integer, primary_key=True)
    name_type_order = db.Column(db.String(64), unique=True, nullable=False)

    def __init__(self, name_type_order=None):
        self.name_type_order = name_type_order

    def __repr__(self):
        return "<STDTypeOrder(name_type_order='%s')>" % self.name_type_order


class ManufactureToOrder(db.Model):
    __tablename__ = "ManufactureToOrder"
    id = db.Column(db.Integer, primary_key=True)
    id_standard_order = db.Column(db.Integer, db.ForeignKey('STDAdmissionOrder.id', ondelete='CASCADE'))
    id_manufacture = db.Column(db.Integer, db.ForeignKey('ManufactureFactory.id', ondelete='CASCADE'))
    default_for_order = db.Column(db.Boolean)

    order = ['id', 'id_standard_order', 'id_manufacture', 'default_for_order']
    list_tab_name = [{'id_standard_order': 'Стандартный наряд',
                      'id_manufacture': 'Производственный фактор',
                      'default_for_order': 'Изменяемость'}]

    in_page = 50
    page = 0

    def __init__(self, id_standard_order=None, id_manufacture=None):
        self.id_standard_order = id_standard_order
        self.id_manufacture = id_manufacture

    def __repr__(self):
        return "<ManufactureToOrder(id_standard_order='%s', id_manufacture='%s')" % (self.id_standard_order,
                                                                                     self.id_manufacture)


class AttachmentsToOrder(db.Model):
    __tablename__ = "AttachmentsToOrder"
    id = db.Column(db.Integer, primary_key=True)
    id_standard_order = db.Column(db.Integer, db.ForeignKey('STDAdmissionOrder.id', ondelete='CASCADE'))
    id_attachments = db.Column(db.Integer, db.ForeignKey('STDAttachmentsOrder.id', ondelete='CASCADE'))
    default_for_order = db.Column(db.Boolean)

    order = ['id', 'id_standard_order', 'id_attachments', 'default_for_order']
    list_tab_name = [{'id_standard_order': 'Стандартный наряд',
                      'id_attachments': 'Приложение',
                      'default_for_order': 'Изменяемость'}]

    in_page = 50
    page = 0

    def __init__(self, id_standard_order=None, id_attachments=None):
        self.id_standard_order = id_standard_order
        self.id_attachments = id_attachments

    def __repr__(self):
        return "<ManufactureToOrder(id_standard_order='%s', id_attachments='%s')" % (self.id_standard_order,
                                                                                     self.id_attachments)


class STDAttachmentsOrder(db.Model):
    __tablename__ = "STDAttachmentsOrder"
    id = db.Column(db.Integer, primary_key=True)
    sort_attachments = db.Column(db.Integer, unique=False, nullable=True)
    note_attachments = db.Column(db.String(128), unique=False, nullable=True)
    name_attachments = db.Column(db.String(64), unique=False, nullable=True)
    id_type_attachments = db.Column(db.Integer, db.ForeignKey('STDTypeAttachments.id', ondelete='CASCADE'))

    order = ['id', 'sort_attachments', 'note_attachments', 'name_attachments', 'id_type_attachments']
    list_tab_name = [{'sort_attachments': 'Порядковый №',
                      'note_attachments': 'Примечание по приложению',
                      'name_attachments': 'Наименование файла/ссылки',
                      'id_type_attachments': 'Тип приложения'}]

    in_page = 50
    page = 0

    def __init__(self, sort_attachments=None, note_attachments=None, name_attachments=None, id_type_attachments=None):
        self.sort_attachments = sort_attachments
        self.note_attachments = note_attachments
        self.name_attachments = name_attachments
        self.id_type_attachments = id_type_attachments

    def __repr__(self):
        return "<STDAttachmentsOrder(note_attachments='%s')" % self.note_attachments


class STDTypeAttachments(db.Model):
    __tablename__ = "STDTypeAttachments"
    id = db.Column(db.Integer, primary_key=True)
    type_attachments = db.Column(db.String(16), unique=False, nullable=True)

    order = ['id', 'type_attachments']
    list_tab_name = [{'type_attachments': 'Тип приложения'}]

    in_page = 50
    page = 0

    def __init__(self, type_attachments=None):
        self.type_attachments = type_attachments

    def __repr__(self):
        return "<STDTypeAttachments(type_attachments='%s')" % self.type_attachments


class AdmissionOrder(db.Model):
    __tablename__ = "AdmissionOrder"
    id = db.Column(db.Integer, primary_key=True)
    std_admission_order_name = db.Column(db.String(250), unique=False, nullable=True)
    number_order = db.Column(db.Integer, unique=False, nullable=True)
    name_order = db.Column(db.String(500), unique=False, nullable=True)
    id_list_worker_order = db.Column(db.Integer, unique=False, nullable=True)
    begin_order = db.Column(db.Date(), unique=False, nullable=True)
    end_order = db.Column(db.Date(), unique=False, nullable=True)
    storage = db.Column(db.Boolean)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id', 'std_admission_order_name', 'number_order', 'name_order', 'id_list_worker_order', 'begin_order',
             'end_order', 'storage', 'access_status']
    list_tab_name = [{'std_admission_order_name': 'Наименование стандартного наряда',
                      'number_order': 'Номер',
                      'name_order': 'Наименование работ',
                      'id_list_worker_order': 'Группа работников',
                      'begin_order': 'Начало',
                      'end_order': 'Окончание',
                      'storage': 'Сдан',
                      'access_status': 'Доступ'}]

    in_page = 50
    page = 0

    def __init__(self, std_admission_order_name=None, number_order=None, name_order=None, id_list_worker_order=None,
                 begin_order=None, end_order=None, storage=False, access_status=None):
        self.std_admission_order_name = std_admission_order_name
        self.number_order = number_order
        self.name_order = name_order
        self.id_list_worker_order = id_list_worker_order
        self.begin_order = begin_order
        self.end_order = end_order
        self.storage = storage
        self.access_status = access_status

    def __repr__(self):
        return "<AdmissionOrder(number_order='%s', name_order='%s')" % (self.number_order, self.name_order)


class InnerWorker(db.Model):
    __tablename__ = "InnerWorker"
    id = db.Column(db.Integer, primary_key=True)
    id_group_worker = db.Column(db.Integer, db.ForeignKey('GroupWorker.id', ondelete='CASCADE'))
    id_worker = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_functional = db.Column(db.Integer, db.ForeignKey('STDFunctional.id', ondelete='CASCADE'))

    order = ['id', 'id_worker', 'id_functional']
    list_tab_name = [{'id_group_worker': 'Группа работников',
                      'id_worker': 'ФИО',
                      'id_functional': 'Функция'}]

    in_page = 50
    page = 0

    def __init__(self, id_group_worker=None, id_worker=None, id_functional=None):
        self.id_group_worker = id_group_worker
        self.id_worker = id_worker
        self.id_functional = id_functional

    def __repr__(self):
        return "<InnerWorker(id_group_worker='%s', id_worker='%s')" % (self.id_group_worker, self.id_worker)


class GroupWorker(db.Model):
    __tablename__ = "GroupWorker"
    id = db.Column(db.Integer, primary_key=True)
    name_group = db.Column(db.String(128), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id', 'name_group', 'access_status']
    list_tab_name = [{'name_group': 'Наименование группы работников',
                      'access_status': 'Функция'}]

    in_page = 50
    page = 0

    def __init__(self, name_group=None, access_status=None):
        self.name_group = name_group
        self.access_status = access_status

    def __repr__(self):
        return "<GroupWorker(name_group='%s')" % self.name_group

