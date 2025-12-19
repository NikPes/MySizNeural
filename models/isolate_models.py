from app import db


class Isolate(db.Model):
    __tablename__ = "Isolate"
    id = db.Column(db.Integer, primary_key=True)
    id_div_isolate = db.Column(db.Integer, db.ForeignKey('Division.id', ondelete='CASCADE'))
    name_isolate = db.Column(db.String(250), index=False, unique=False, nullable=True)
    begin_date = db.Column(db.Date(), unique=False, nullable=True)
    inventory_number = db.Column(db.String(32), unique=False, nullable=True)
    hose_pressure = db.Column(db.Integer, unique=False, nullable=True)
    carrying_capacity = db.Column(db.Integer, unique=False, nullable=True)
    inspection_period = db.Column(db.Integer, unique=False, nullable=True)
    test_period = db.Column(db.Integer, unique=False, nullable=True)
    inspection_date = db.Column(db.Date(), unique=False, nullable=True)
    test_date = db.Column(db.Date(), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'id_div_isolate',
             'name_isolate',
             'begin_date',
             'inventory_number',
             'inspection_date',
             'inspection_period',
             'test_date',
             'hose_pressure',
             'carrying_capacity',
             'test_period']
    list_tab_name = [{'id_div_isolate': 'Относится к службе',
                      'name_isolate': 'Наименование',
                      'begin_date': 'Поступление',
                      'inventory_number': 'Инв. №',
                      'inspection_date': 'Дата осмотра',
                      'inspection_period': 'Период осмотра',
                      'hose_pressure': 'Давление исп. кПа',
                      'carrying_capacity': 'Масса исп.',
                      'test_date': 'Дата исп.',
                      'test_period': 'Период исп.'}]
    # type of field: inputField, intField, floatField, checkList, dropField, dateField
    type_field = [{'id_div_isolate': 'dropField',
                   'name_isolate': 'inputField',
                   'begin_date': 'dateField',
                   'inventory_number': 'inputField',
                   'inspection_date': 'dateField',
                   'inspection_period': 'intField',
                   'hose_pressure': 'intField',
                   'carrying_capacity': 'intField',
                   'test_date': 'dateField',
                   'test_period': 'intField'}]

    in_page = 30
    page = 0

    def __init__(self, id_div_isolate, name_isolate, inventory_number, hose_pressure, carrying_capacity,
                 inspection_period, test_period, inspection_date, test_date, access_status, begin_date):
        self.id_div_isolate = id_div_isolate
        self.name_isolate = name_isolate
        self.inventory_number = inventory_number
        self.hose_pressure = hose_pressure
        self.carrying_capacity = carrying_capacity
        self.inspection_period = inspection_period
        self.test_period = test_period
        self.inspection_date = inspection_date
        self.test_date = test_date
        self.access_status = access_status
        self.begin_date = begin_date

    def __repr__(self):
        return "<Isolate(name_isolate='%s', inventory_number='%s')>" % (self.name_isolate,
                                                                        self.inventory_number)


class JournalIsolate(db.Model):
    __tablename__ = "JournalIsolate"
    id = db.Column(db.Integer, primary_key=True)
    division = db.Column(db.String(150), index=False, unique=False, nullable=True)
    name_isolate = db.Column(db.String(250), index=False, unique=False, nullable=True)
    inventory_number = db.Column(db.String(32), unique=False, nullable=True)
    hose_pressure = db.Column(db.Integer, unique=False, nullable=True)
    result_hose_pressure = db.Column(db.String(8), unique=False, nullable=True)
    carrying_capacity = db.Column(db.Integer, unique=False, nullable=True)
    inspection_date = db.Column(db.Date(), unique=False, nullable=True)
    result_inspection = db.Column(db.String(8), unique=False, nullable=True)
    next_inspection_date = db.Column(db.Date(), unique=False, nullable=True)
    test_date = db.Column(db.Date(), unique=False, nullable=True)
    result_test_rope = db.Column(db.String(8), unique=False, nullable=True)
    result_test_belt = db.Column(db.String(8), unique=False, nullable=True)
    next_test_date = db.Column(db.Date(), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)
    begin_date = db.Column(db.Date(), unique=False, nullable=True)

    order = ['id',
             'begin_date',
             'type_test',
             'division',
             'name_isolate',
             'inventory_number',
             'inspection_date',
             'result_inspection',
             'next_inspection_date',
             'hose_pressure',
             'result_hose_pressure',
             'carrying_capacity',
             'test_date',
             'result_test_belt',
             'result_test_rope',
             'next_test_date',
             'access_status']
    list_tab_name = [{'type_test': 'Вид работ',
                      'begin_date': 'Дата ввода',
                      'division': 'Относится к службе',
                      'name_isolate': 'Наименование',
                      'inventory_number': 'Инв. №',
                      'inspection_date': 'Дата осмотра',
                      'result_inspection': 'Результат осмотра',
                      'next_inspection_date': 'След. осмотр',
                      'hose_pressure': 'Давление исп. кПа',
                      'result_hose_pressure': 'Результат герметич.',
                      'carrying_capacity': 'Масса исп.',
                      'test_date': 'Дата исп.',
                      'result_test_rope': 'Результат веревка',
                      'result_test_belt': 'Результат пояс',
                      'next_test_date': 'След. исп.'}]
    # type of field: inputField, intField, floatField, checkList, dropField, dateField
    type_field = [{'type_test': 'dateField',
                   'begin_date': 'dropField',
                   'division': 'dropField',
                   'name_isolate': 'inputField',
                   'inventory_number': 'inputField',
                   'hose_pressure': 'intField',
                   'result_hose_pressure': 'dropField',
                   'carrying_capacity': 'intField',
                   'inspection_date': 'dateField',
                   'result_inspection': 'dropField',
                   'next_inspection_date': 'dateField',
                   'test_date': 'dateField',
                   'result_test_rope': 'dropField',
                   'result_test_belt': 'dropField',
                   'next_test_date': 'dateField'}]

    in_page = 30
    page = 0

    def __init__(self, division, name_isolate, inventory_number, hose_pressure, result_hose_pressure, carrying_capacity,
                 inspection_date, result_inspection, next_inspection_date, test_date, result_test_rope,
                 result_test_belt, next_test_date, access_status, begin_date):
        self.division = division
        self.name_isolate = name_isolate
        self.inventory_number = inventory_number
        self.hose_pressure = hose_pressure
        self.result_hose_pressure = result_hose_pressure
        self.carrying_capacity = carrying_capacity
        self.inspection_date = inspection_date
        self.result_inspection = result_inspection
        self.next_inspection_date = next_inspection_date
        self.test_date = test_date
        self.result_test_rope = result_test_rope
        self.result_test_belt = result_test_belt
        self.next_test_date = next_test_date
        self.access_status = access_status
        self.begin_date = begin_date

    def __repr__(self):
        return "<JournalIsolate(name_isolate='%s', inventory_number='%s')>" % (self.name_isolate,
                                                                               self.inventory_number)


class STDResultIsolate(db.Model):
    __tablename__ = "STDResultIsolate"
    id = db.Column(db.Integer, primary_key=True)
    result_isolate = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, result_isolate=None):
        self.result_isolate = result_isolate

    def __repr__(self):
        return "<STDResultIsolate(result_isolate='%s')>" % self.result_isolate
