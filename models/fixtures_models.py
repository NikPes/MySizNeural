from app import db


class Fixtures(db.Model):
    __tablename__ = "Fixtures"
    id = db.Column(db.Integer, primary_key=True)
    id_div_fixtures = db.Column(db.Integer, db.ForeignKey('Division.id', ondelete='CASCADE'))
    fixtures = db.Column(db.String(250), index=False, unique=False, nullable=True)
    inventory_number = db.Column(db.String(32), unique=False, nullable=True)
    carrying_capacity = db.Column(db.String(32), unique=False, nullable=True)
    production_repairs = db.Column(db.String(250), index=False, unique=False, nullable=True)
    begin_date = db.Column(db.Date(), unique=False, nullable=True)
    inspection = db.Column(db.Integer, db.ForeignKey('STDYesNo.id', ondelete='CASCADE'))
    static_test = db.Column(db.Integer, db.ForeignKey('STDYesNo.id', ondelete='CASCADE'))
    dynamic_test = db.Column(db.Integer, db.ForeignKey('STDYesNo.id', ondelete='CASCADE'))
    test_date = db.Column(db.Date(), unique=False, nullable=True)
    result_test = db.Column(db.Integer, db.ForeignKey('STDResultTest.id', ondelete='CASCADE'))
    periodicity_test = db.Column(db.Integer, unique=False, nullable=True)
    form_act = db.Column(db.Integer, db.ForeignKey('STDFormAct.id', ondelete='CASCADE'))
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'fixtures',
             'inventory_number',
             'carrying_capacity',
             'production_repairs',
             'begin_date',
             'inspection',
             'static_test',
             'dynamic_test',
             'test_date',
             'result_test',
             'periodicity_test',
             'form_act']
    list_tab_name = [{'id_div_fixtures': 'Относится к службе',
                      'fixtures': 'Наименование',
                      'inventory_number': 'Инв. №',
                      'carrying_capacity': 'Грузоподъемность',
                      'production_repairs': 'Ремонты',
                      'begin_date': 'Дата ввода',
                      'inspection': 'Осмотр',
                      'static_test': 'Статическое испытание',
                      'dynamic_test': 'Динамическое испытание',
                      'test_date': 'Дата испытания',
                      'result_test': 'Результат испытания',
                      'periodicity_test': 'Период',
                      'form_act': 'Форма акта'}]
    # type of field: inputField, checkList, dropField, dateField, intField
    type_field = [{'id_div_fixtures': 'dropField',
                   'fixtures': 'inputField',
                   'inventory_number': 'inputField',
                   'carrying_capacity': 'intField',
                   'production_repairs': 'inputField',
                   'begin_date': 'dateField',
                   'inspection': 'dropField',
                   'static_test': 'dropField',
                   'dynamic_test': 'dropField',
                   'test_date': 'dateField',
                   'result_test': 'dropField',
                   'periodicity_test': 'intField',
                   'form_act': 'dropField'}]

    in_page = 30
    page = 0

    def __init__(self, id_div_fixtures, fixtures, inventory_number, carrying_capacity, production_repairs, begin_date,
                 inspection, static_test, dynamic_test, test_date, result_test, periodicity_test, form_act,
                 access_status):
        self.id_div_fixtures = id_div_fixtures
        self.fixtures = fixtures
        self.inventory_number = inventory_number
        self.carrying_capacity = carrying_capacity
        self.production_repairs = production_repairs
        self.begin_date = begin_date
        self.inspection = inspection
        self.static_test = static_test
        self.dynamic_test = dynamic_test
        self.test_date = test_date
        self.result_test = result_test
        self.periodicity_test = periodicity_test
        self.form_act = form_act
        self.access_status = access_status

    def __repr__(self):
        return "<Fixtures(fixtures='%s', test_date='%s')>" % (self.fixtures,
                                                              self.test_date)


class JournalFixtures(db.Model):
    __tablename__ = "JournalFixtures"
    id = db.Column(db.Integer, primary_key=True)
    division = db.Column(db.String(150), index=False, unique=False, nullable=True)
    fixtures = db.Column(db.String(250), index=False, unique=False, nullable=True)
    inventory_number = db.Column(db.String(32), unique=False, nullable=True)
    carrying_capacity = db.Column(db.Integer, unique=False, nullable=True)
    previous_test_date = db.Column(db.Date(), unique=False, nullable=True)
    test_reason = db.Column(db.String(24), unique=False, nullable=True)
    production_repairs = db.Column(db.String(250), index=False, unique=False, nullable=True)
    inspection = db.Column(db.String(8), unique=False, nullable=True)
    static_test = db.Column(db.String(8), unique=False, nullable=True)
    dynamic_test = db.Column(db.String(8), unique=False, nullable=True)
    test_date = db.Column(db.Date(), unique=False, nullable=True)
    result_test = db.Column(db.Integer, db.ForeignKey('STDResultTest.id', ondelete='CASCADE'))
    next_test_date = db.Column(db.Date(), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)
    form_act = db.Column(db.Integer, db.ForeignKey('STDFormAct.id', ondelete='CASCADE'))

    order = ['id',
             'division',
             'fixtures',
             'inventory_number',
             'carrying_capacity',
             'previous_test_date',
             'test_reason',
             'production_repairs',
             'inspection',
             'static_test',
             'dynamic_test',
             'test_date',
             'result_test',
             'next_test_date',
             'form_act']

    list_tab_name = [{'division': 'Служба',
                      'fixtures': 'Наименование',
                      'inventory_number': 'Инв. №',
                      'carrying_capacity': 'Грузоподъемность',
                      'previous_test_date': 'Предыдущая дата испытания',
                      'test_reason': 'Причина испытания',
                      'production_repairs': 'Ремонты',
                      'inspection': 'Осмотр',
                      'static_test': 'Статическое испытание',
                      'dynamic_test': 'Динамическое испытание',
                      'test_date': 'Дата испытания',
                      'result_test': 'Результат испытания',
                      'next_test_date': 'Следующая дата испытания',
                      'form_act': 'Форма акта'}]
    # type of field: inputField, checkList, dropField, dateField, intField
    type_field = [{'division': 'inputField',
                   'fixtures': 'inputField',
                   'inventory_number': 'inputField',
                   'carrying_capacity': 'intField',
                   'previous_test_date': 'dateField',
                   'test_reason': 'dropField',
                   'production_repairs': 'inputField',
                   'inspection': 'inputField',
                   'static_test': 'inputField',
                   'dynamic_test': 'inputField',
                   'test_date': 'dateField',
                   'result_test': 'dropField',
                   'next_test_date': 'dateField',
                   'form_act': 'dropField'}]

    in_page = 30
    page = 0

    def __init__(self, division, fixtures, inventory_number, carrying_capacity, previous_test_date,
                 test_reason, production_repairs, inspection, static_test, dynamic_test, test_date, result_test,
                 next_test_date, access_status, form_act):
        self.division = division
        self.fixtures = fixtures
        self.inventory_number = inventory_number
        self.carrying_capacity = carrying_capacity
        self.previous_test_date = previous_test_date
        self.test_reason = test_reason
        self.production_repairs = production_repairs
        self.inspection = inspection
        self.static_test = static_test
        self.dynamic_test = dynamic_test
        self.test_date = test_date
        self.result_test = result_test
        self.next_test_date = next_test_date
        self.access_status = access_status
        self.form_act = form_act

    def __repr__(self):
        return "<JournalFixtures(fixtures='%s', inventory_number='%s')>" % (self.fixtures,
                                                                            self.inventory_number)


class MemberCommissionFixture(db.Model):
    __tablename__ = "MemberCommissionFixture"
    id = db.Column(db.Integer, primary_key=True)
    id_member = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_role = db.Column(db.Integer, db.ForeignKey('STDRoleCommissionFixture.id', ondelete='CASCADE'))
    order_commission = db.Column(db.String(48), nullable=False)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'id_member',
             'id_role',
             'order_commission']

    def __init__(self, id_member, id_role, order_commission, access_status):
        self.id_member = id_member
        self.id_role = id_role
        self.order_commission = order_commission
        self.access_status = access_status

    def __repr__(self):
        return "<MemberCommissionFixture(id_member='%s', id_role='%s')>" % (self.id_member,
                                                                            self.id_role)


class STDFormAct(db.Model):
    __tablename__ = "STDFormAct"
    id = db.Column(db.Integer, primary_key=True)
    name_form = db.Column(db.String(48), unique=True, nullable=False)
    dop_info = db.Column(db.String(64), unique=True, nullable=False)

    def __init__(self, name_form=None, dop_info=None):
        self.name_form = name_form
        self.dop_info = dop_info

    def __repr__(self):
        return "<STDFormAct(name_form='%s')>" % self.name_form


class STDRoleCommissionFixture(db.Model):
    __tablename__ = "STDRoleCommissionFixture"
    id = db.Column(db.Integer, primary_key=True)
    std_role = db.Column(db.String(48), unique=True, nullable=False)

    def __init__(self, std_role):
        self.std_role = std_role

    def __repr__(self):
        return "<STDRoleCommissionFixture(std_role='%s')>" % self.std_role


class STDTestReason(db.Model):
    __tablename__ = "STDTestReason"
    id = db.Column(db.Integer, primary_key=True)
    reason = db.Column(db.String(24), unique=True, nullable=False)

    def __init__(self, reason):
        self.reason = reason

    def __repr__(self):
        return "<STDTestReason(reason='%s')>" % self.reason


class STDYesNo(db.Model):
    __tablename__ = "STDYesNo"
    id = db.Column(db.Integer, primary_key=True)
    yes_no = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, yes_no):
        self.yes_no = yes_no

    def __repr__(self):
        return "<STDYesNo(yes_no='%s')>" % self.yes_no


class STDResultTest(db.Model):
    __tablename__ = "STDResultTest"
    id = db.Column(db.Integer, primary_key=True)
    result_test = db.Column(db.String(64), unique=True, nullable=False)

    def __init__(self, result_test):
        self.result_test = result_test

    def __repr__(self):
        return "<STDResultTest(result_test='%s')>" % self.result_test
