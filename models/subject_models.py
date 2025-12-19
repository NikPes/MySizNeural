from app import db


class Subject(db.Model):
    __tablename__ = "Subject"
    id = db.Column(db.Integer, primary_key=True)
    name_subject = db.Column(db.String(150), index=False, unique=False, nullable=True)
    name_city = db.Column(db.String(150), index=False, unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id', 'name_subject', 'name_city', 'access_status']

    in_page = 30
    page = 0

    def __init__(self, name_subject, name_city, access_status):
        self.name_subject = name_subject
        self.name_city = name_city
        self.access_status = access_status

    def __repr__(self):
        return "<Subject(name_subject='%s', access_status='%s')>" % (self.name_subject,
                                                                     self.access_status)


class SubjectDiv(db.Model):
    __tablename__ = "SubjectDiv"
    id = db.Column(db.Integer, primary_key=True)
    id_subject = db.Column(db.Integer, db.ForeignKey('Subject.id', ondelete='CASCADE'))
    id_division = db.Column(db.Integer, db.ForeignKey('Division.id', ondelete='CASCADE'))

    order = ['id', 'id_division']

    in_page = 10
    page = 0

    def __init__(self, id_subject, id_division):
        self.id_subject = id_subject
        self.id_division = id_division

    def __repr__(self):
        return "<SubjectDiv(id_subject='%s', id_division='%s')>" % (self.id_subject,
                                                                    self.id_division)
