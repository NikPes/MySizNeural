from app import db


class CompanyContractor(db.Model):
    __tablename__ = "CompanyContractor"
    id = db.Column(db.Integer, primary_key=True)
    name_company = db.Column(db.String(128), unique=False, nullable=True)
    store_note = db.Column(db.String(128), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id', 'name_company', 'store_note', 'access_status']
    list_tab_name = [{'name_company': 'Фирма',
                      'store_note': 'Наименование работ',
                      'access_status': 'доступ'}]

    in_page = 50
    page = 0

    def __init__(self, name_company=None, store_note=None, access_status=None):
        self.name_company = name_company
        self.store_note = store_note
        self.access_status = access_status

    def __repr__(self):
        return "<CompanyContractor(name_company='%s', store_note='%s')" % (self.name_company, self.store_note)


class WorkingCompany(db.Model):
    __tablename__ = "WorkingCompany"
    id = db.Column(db.Integer, primary_key=True)
    id_company = db.Column(db.Integer, db.ForeignKey('CompanyContractor.id', ondelete='CASCADE'))
    fio = db.Column(db.String(100), unique=False, nullable=False)
    dob = db.Column(db.Integer, unique=False, nullable=True)
    date_briefing = db.Column(db.Date(), unique=False, nullable=True)
    id_position = db.Column(db.Integer, db.ForeignKey('AllPositionCompany.id', ondelete='CASCADE'))
    id_electric = db.Column(db.Integer, db.ForeignKey('STDElectric.id', ondelete='CASCADE'))
    id_rating = db.Column(db.Integer, db.ForeignKey('STDRating.id', ondelete='CASCADE'))
    id_functional = db.Column(db.Integer, db.ForeignKey('STDFunctional.id', ondelete='CASCADE'))

    order = ['id', 'id_company', 'fio', 'dob', 'id_position', 'id_functional', 'id_rating', 'id_electric',
             'date_briefing']
    list_tab_name = [{'id_company': 'Наименование компании',
                      'fio': 'ФИО',
                      'dob': 'Дата рождения',
                      'id_position': 'Должность/профессия',
                      'id_functional': 'Функция',
                      'id_rating': 'Разряд',
                      'id_electric': 'Группа',
                      'date_briefing': 'Инструктаж'}]

    in_page = 50
    page = 0

    def __init__(self, id_company=None, fio=None, dob=None, date_briefing=None, id_position=None, id_electric=None,
                 id_functional=None, id_rating=None):
        self.id_company = id_company
        self.fio = fio
        self.dob = dob
        self.date_briefing = date_briefing
        self.id_position = id_position
        self.id_functional = id_functional
        self.id_electric = id_electric
        self.id_rating = id_rating

    def __repr__(self):
        return "<WorkingCompany(id_company='%s', fio='%s')" % (self.id_company, self.fio)


class AllPositionCompany(db.Model):
    __tablename__ = "AllPositionCompany"
    id = db.Column(db.Integer, primary_key=True)
    position = db.Column(db.String(100), index=False, unique=False, nullable=True)
    id_meaning_pos = db.Column(db.Integer, db.ForeignKey('STDMeaningPos.id', ondelete='CASCADE'))

    order = ['id', 'position', 'id_meaning_pos']
    list_tab_name = [{'position': 'Должность/профессия',
                      'id_meaning_pos': 'Персонал'}]

    in_page = 10
    page = 0

    def __init__(self, position=None, id_meaning_pos=None):
        self.position = position
        self.id_meaning_pos = id_meaning_pos

    def __repr__(self):
        return "<AllPositionCompany(position='%s', id_meaning_pos='%s')>" % (self.position, self.id_meaning_pos)


class STDFunctional(db.Model):
    __tablename__ = "STDFunctional"
    id = db.Column(db.Integer, primary_key=True)
    functional = db.Column(db.String(60), index=False, unique=False, nullable=True)

    order = ['id', 'functional']
    list_tab_name = [{'functional': 'Функция'}]

    in_page = 10
    page = 0

    def __init__(self, functional=None):
        self.functional = functional

    def __repr__(self):
        return "<STDFunctional(functional='%s')>" % self.functional

