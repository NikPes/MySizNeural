from app import db


class ManufactureFactory(db.Model):
    __tablename__ = "ManufactureFactory"
    id = db.Column(db.Integer, primary_key=True)
    name_factory = db.Column(db.String(256), unique=False, nullable=True)
    id_type_order = db.Column(db.Integer, db.ForeignKey('STDTypeOrder.id', ondelete='CASCADE'))
    on_show = db.Column(db.Boolean)

    order = ['id', 'name_factory', 'id_type_order', 'on_show']
    list_tab_name = [{'name_factory': 'Производственный фактор',
                      'id_type_order': 'Тип работ',
                      'on_show': 'Отобразить'}]
    type_field = [{'name_factory': 'inputField',
                   'id_type_order': 'dropField',
                   'on_show': 'dropField'}]

    in_page = 50
    page = 0

    def __init__(self, name_factory=None, id_type_order=None, on_show=None):
        self.name_factory = name_factory
        self.id_type_order = id_type_order
        self.on_show = on_show

    def __repr__(self):
        return "<ManufactureFactory(name_factory='%s', id_type_order='%s')" % (self.name_factory, self.id_type_order)


class FactoryInOrder(db.Model):
    __tablename__ = "FactoryInOrder"
    id = db.Column(db.Integer, primary_key=True)
    id_admission_order = db.Column(db.Integer, db.ForeignKey('AdmissionOrder.id', ondelete='CASCADE'))
    id_manufacture_factory = db.Column(db.Integer, db.ForeignKey('ManufactureFactory.id', ondelete='CASCADE'))

    order = ['id', 'id_admission_order', 'id_manufacture_factory']
    list_tab_name = [{'id_manufacture_factory': 'Производственный фактор'}]

    in_page = 50
    page = 0

    def __init__(self, id_admission_order=None, id_manufacture_factory=None):
        self.id_admission_order = id_admission_order
        self.id_manufacture_factory = id_manufacture_factory

    def __repr__(self):
        return "<FactoryInOrder(id_admission_order='%s', id_manufacture_factory='%s')" % (self.id_admission_order,
                                                                                          self.id_manufacture_factory)


class SafetyMeasures(db.Model):
    __tablename__ = "SafetyMeasures"
    id = db.Column(db.Integer, primary_key=True)
    note_measures = db.Column(db.String(128), unique=False, nullable=True)
    id_theme_measures = db.Column(db.Integer, db.ForeignKey('STDThemeMeasures.id', ondelete='CASCADE'))
    id_section_in_measures = db.Column(db.Integer, db.ForeignKey('STDSectionInMeasures.id', ondelete='CASCADE'))

    order = ['id', '#id#', 'note_measures', 'id_theme_measures', 'id_section_in_measures']
    list_tab_name = [{'#id#': '#id#',
                      'note_measures': 'Примечание по мероприятию',
                      'id_theme_measures': 'Тема',
                      'id_section_in_measures': 'Секция в теме'}]

    in_page = 50
    page = 0

    def __init__(self, note_measures=None, id_theme_measures=None, id_section_in_measures=None):
        self.note_measures = note_measures
        self.id_theme_measures = id_theme_measures
        self.id_section_in_measures = id_section_in_measures

    def __repr__(self):
        return "<SafetyMeasures(note_measures='%s', id_theme_measures='%s')" % (self.note_measures,
                                                                                self.id_theme_measures)


class MeasuresInFactory(db.Model):
    __tablename__ = "MeasuresInFactory"
    id = db.Column(db.Integer, primary_key=True)
    id_manufacture_factory = db.Column(db.Integer, db.ForeignKey('ManufactureFactory.id', ondelete='CASCADE'))
    id_safety_measures = db.Column(db.Integer, db.ForeignKey('SafetyMeasures.id', ondelete='CASCADE'))

    order = ['id', 'id_safety_measures', 'id_manufacture_factory', 'note_measures']
    list_tab_name = [{'id_safety_measures': '#id#',
                      'note_measures': 'Примечание по мероприятию'}]

    in_page = 50
    page = 0

    def __init__(self, id_safety_measures=None, id_manufacture_factory=None):
        self.id_safety_measures = id_safety_measures
        self.id_manufacture_factory = id_manufacture_factory

    def __repr__(self):
        return "<MeasuresInFactory(id_safety_measures='%s'," \
               "id_manufacture_factory='%s')" % (self.id_safety_measures,
                                                 self.id_manufacture_factory)


class STDThemeMeasures(db.Model):
    __tablename__ = "STDThemeMeasures"
    id = db.Column(db.Integer, primary_key=True)
    theme_measures = db.Column(db.String(48), unique=False, nullable=True)

    def __init__(self, theme_measures=None):
        self.theme_measures = theme_measures

    def __repr__(self):
        return "<STDThemeMeasures(theme_measures='%s')>" % self.theme_measures


class STDSectionInMeasures(db.Model):
    __tablename__ = "STDSectionInMeasures"
    id = db.Column(db.Integer, primary_key=True)
    name_section = db.Column(db.String(48), unique=False, nullable=True)

    def __init__(self, name_section=None):
        self.name_section = name_section

    def __repr__(self):
        return "<STDSectionInMeasures(name_section='%s')>" % self.name_section
