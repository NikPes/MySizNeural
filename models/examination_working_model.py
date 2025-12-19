from app import db


class ExaminationWorking(db.Model):
    __tablename__ = "ExaminationWorking"
    id = db.Column(db.Integer, primary_key=True)
    fio = db.Column(db.String(100), unique=False, nullable=False)
    protocol_number = db.Column(db.String(32), unique=False, nullable=True)
    date_examination = db.Column(db.Date(), unique=False, nullable=True)
    position = db.Column(db.String(100), index=False, unique=False, nullable=True)
    division = db.Column(db.String(150), index=False, unique=False, nullable=True)
    pos_type = db.Column(db.String(16), unique=False, nullable=False)
    approved_commission = db.Column(db.String(32), unique=False, nullable=False)
    name_programme = db.Column(db.String(500), unique=False, nullable=True)
    time_in_programme = db.Column(db.FLOAT, unique=False, nullable=True)
    approved_programme = db.Column(db.String(250), unique=False, nullable=True)
    result_exam = db.Column(db.String(48), unique=False, nullable=True)
    type_exam = db.Column(db.String(48), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'fio',
             'protocol_number',
             'approved_commission',
             'date_examination',
             'position',
             'name_programme',
             'pos_type',
             'time_in_programme',
             'approved_programme',
             'result_exam',
             'type_exam']
    list_tab_name = [{'fio': 'ФИО',
                      'protocol_number': 'Протокол',
                      'approved_commission': 'Комиссия',
                      'date_examination': 'Дата',
                      'position': 'Основная профессия',
                      'division': 'Служба',
                      'name_programme': 'По программе',
                      'pos_type': 'Тип профессии',
                      'time_in_programme': 'Время',
                      'approved_programme': 'Утверждена',
                      'result_exam': 'Результат проверки',
                      'type_exam': 'Причина'}]
    # type of field: inputField, checkList, dropField, dateField, intField, floatField
    type_field = [{'fio': 'checkList',
                   'protocol_number': 'inputField',
                   'date_examination': 'dateField',
                   'approved_commission': 'inputField',
                   'position': 'inputField',
                   'division': 'Служба',
                   'name_programme': 'inputField',
                   'pos_type': 'inputField',
                   'time_in_programme': 'floatField',
                   'approved_programme': 'inputField',
                   'result_exam': 'inputField',
                   'type_exam': 'inputField'}]

    in_page = 30
    page = 0

    def __init__(self, fio, protocol_number, date_examination, position, division, pos_type,
                 approved_commission, name_programme, time_in_programme, approved_programme, result_exam, type_exam,
                 access_status):
        self.fio = fio
        self.protocol_number = protocol_number
        self.date_examination = date_examination
        self.position = position
        self.division = division
        self.pos_type = pos_type
        self.approved_commission = approved_commission
        self.name_programme = name_programme
        self.time_in_programme = time_in_programme
        self.approved_programme = approved_programme
        self.result_exam = result_exam
        self.type_exam = type_exam
        self.access_status = access_status

    def __repr__(self):
        return "<ExaminationWorking(fio='%s', protocol_number='%s', date_examination='%s')>" % (self.fio,
                                                                                                self.protocol_number,
                                                                                                self.date_examination)


class EditMemberCommissionExamination(db.Model):
    __tablename__ = "EditMemberCommissionExamination"
    id = db.Column(db.Integer, primary_key=True)
    id_working = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_std_role_commission_exam = db.Column(db.Integer, db.ForeignKey('STDRoleCommissionExamination.id', ondelete='CASCADE'))
    id_std_type_commission_exam = db.Column(db.Integer, db.ForeignKey('STDTypeExamCommission.id', ondelete='CASCADE'))
    writ_date = db.Column(db.String(48), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'writ_date',
             'id_working',
             'id_std_role_commission_exam']
    list_tab_name = [{'id_working': 'ФИО',
                      'id_std_role_commission_exam': 'Роль',
                      'writ_date': 'Приказ комиссии'}]
    # type of field: inputField, checkList, dropField, dateField, intField, floatField
    type_field = [{'id_working': 'dropField',
                   'id_std_role_commission_exam': 'checkList',
                   'writ_date': 'inputField'}]

    in_page = 15
    page = 0

    def __init__(self, id_working, id_std_role_commission_exam, id_std_type_commission_exam, writ_date, access_status):
        self.id_working = id_working
        self.id_std_role_commission_exam = id_std_role_commission_exam
        self.id_std_type_commission_exam = id_std_type_commission_exam
        self.writ_date = writ_date
        self.access_status = access_status

    def __repr__(self):
        return "<EditMemberCommissionExamination(id_working='%s', writ_date='%s')>" % (self.id_working, self.writ_date)


class MemberCommissionExamination(db.Model):
    __tablename__ = "MemberCommissionExamination"
    id = db.Column(db.Integer, primary_key=True)
    id_examination_working = db.Column(db.Integer, db.ForeignKey('ExaminationWorking.id', ondelete='CASCADE'))
    fio = db.Column(db.String(100), unique=False, nullable=False)
    position = db.Column(db.String(100), index=False, unique=False, nullable=True)
    id_std_role_commission_exam = db.Column(db.Integer, db.ForeignKey('STDRoleCommissionExamination.id', ondelete='CASCADE'))

    order = ['id',
             'id_examination_working',
             'fio',
             'position',
             'id_std_role_commission_exam']
    list_tab_name = [{'fio': 'ФИО',
                      'position': 'Профессия',
                      'id_std_role_commission_exam': 'Роль'}]
    # type of field: inputField, checkList, dropField, dateField, intField, floatField
    type_field = [{'fio': 'inputField',
                   'position': 'inputField',
                   'id_std_role_commission_exam': 'dropField'}]

    in_page = 15
    page = 0

    def __init__(self, id_examination_working, fio, position, id_std_role_commission_exam):
        self.id_examination_working = id_examination_working
        self.id_examination_working = fio
        self.position = position
        self.id_std_role_commission_exam = id_std_role_commission_exam

    def __repr__(self):
        return "<MemberCommissionExamination(id_examination_working='%s'," \
               "id_examination_working='%s')>" % (self.id_examination_working,
                                                  self.date_examination)


class STDRoleCommissionExamination(db.Model):
    __tablename__ = "STDRoleCommissionExamination"
    id = db.Column(db.Integer, primary_key=True)
    std_role = db.Column(db.String(48), unique=True, nullable=False)

    def __init__(self, std_role):
        self.std_role = std_role

    def __repr__(self):
        return "<STDRoleCommissionExamination(std_role='%s')>" % self.std_role
