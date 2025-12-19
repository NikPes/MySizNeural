from app import db


class TrainingCourses(db.Model):
    __tablename__ = "TrainingCourses"
    id = db.Column(db.Integer, primary_key=True)
    name_training_courses = db.Column(db.String(500), unique=False, nullable=True)
    period_training_courses = db.Column(db.Integer, unique=False, nullable=True)
    justification_courses = db.Column(db.String(500), unique=False, nullable=True)

    order = ['id', 'name_training_courses', 'period_training_courses', 'justification_courses']

    list_tab_name = [{'name_training_courses': 'Наименование курса',
                      'period_training_courses': 'Период обучения',
                      'justification_courses': 'Обоснование'}]

    in_page = 20
    page = 0

    def __init__(self, name_training_courses=None, period_training_courses=None, justification_courses=None):
        self.name_training_courses = name_training_courses
        self.period_training_courses = period_training_courses
        self.justification_courses = justification_courses

    def __repr__(self):
        return "<TrainingCourses(name_training_courses='%s')" % self.name_training_courses


class KeyTrainingCourses(db.Model):
    __tablename__ = "KeyTrainingCourses"
    id = db.Column(db.Integer, primary_key=True)
    key_training_courses = db.Column(db.String(128), unique=False, nullable=True)
    id_training_courses = db.Column(db.Integer, db.ForeignKey('TrainingCourses.id', ondelete='CASCADE'))

    order = ['id', 'key_training_courses']

    list_tab_name = [{'key_training_courses': 'Ключевые фразы',
                      'id_training_courses': 'Обучающий курс'}]

    in_page = 20
    page = 0

    def __init__(self, key_training_courses=None, id_training_courses=None):
        self.key_training_courses = key_training_courses
        self.id_training_courses = id_training_courses

    def __repr__(self):
        return "<KeyTrainingCourses(key_training_courses='%s')" % self.key_training_courses


class CoursesAllPosition(db.Model):
    __tablename__ = "CoursesAllPosition"
    id = db.Column(db.Integer, primary_key=True)
    id_training_courses = db.Column(db.Integer, db.ForeignKey('TrainingCourses.id', ondelete='CASCADE'))
    id_all_position = db.Column(db.Integer, db.ForeignKey('AllPosition.id', ondelete='CASCADE'))

    order = ['id', 'id_all_position']

    list_tab_name = [{'id_training_courses': 'Наименование курса',
                      'id_all_position': 'Должность/профессия'}]

    in_page = 20
    page = 0

    def __init__(self, id_training_courses=None, id_all_position=None):
        self.id_training_courses = id_training_courses
        self.id_all_position = id_all_position

    def __repr__(self):
        return "<CoursesAllPosition(id_training_courses='%s', id_all_position='%s')" %\
            (self.id_training_courses,
             self.id_all_position)


class WorkingCourses(db.Model):
    __tablename__ = "WorkingCourses"
    id = db.Column(db.Integer, primary_key=True)
    name_in_excel_courses = db.Column(db.String(500), unique=False, nullable=True)
    id_training_courses = db.Column(db.Integer, db.ForeignKey('TrainingCourses.id', ondelete='CASCADE'))
    id_working = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    training_center = db.Column(db.String(250), unique=False, nullable=True)
    serial_documents = db.Column(db.String(128), unique=False, nullable=True)
    date_documents = db.Column(db.Date(), unique=False, nullable=True)

    order = ['id', 'id_training_courses', 'name_in_excel_courses', 'training_center',
             'serial_documents', 'date_documents']

    list_tab_name = [{'name_in_excel_courses': 'Курс из Excel',
                      'id_training_courses': 'Стандартный курс',
                      'training_center': 'Учебный центр',
                      'serial_documents': '№ Документа',
                      'date_documents': 'Дата получения'}]

    in_page = 20
    page = 0

    def __init__(self, id_working=None, name_in_excel_courses=None, id_training_courses=None, training_center=None,
                 serial_documents=None, date_documents=None):
        self.id_working = id_working
        self.name_in_excel_courses = name_in_excel_courses
        self.id_training_courses = id_training_courses
        self.training_center = training_center
        self.serial_documents = serial_documents
        self.date_documents = date_documents

    def __repr__(self):
        return "<WorkingCourses(id_working='%s', id_training_courses='%s')" %\
            (self.id_working,
             self.id_training_courses)
