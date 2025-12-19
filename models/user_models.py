from flask_login import UserMixin
from app import db


class STDStatusUser(db.Model):
    __tablename__ = "STDStatusUser"
    id = db.Column(db.Integer, primary_key=True)
    status_user = db.Column(db.String(60), index=False, unique=False, nullable=True)

    def __init__(self, status_user):
        self.status_user = status_user

    def __repr__(self):
        return "<STDStatusUser(statusUser='%s')>" % self.status_user


class User(UserMixin, db.Model):
    __tablename__ = "User"
    id = db.Column(db.Integer, primary_key=True)
    login_user = db.Column(db.String(60), unique=True, nullable=True)
    hash_pass_user = db.Column(db.String(255), index=False, unique=False, nullable=True)
    status_user = db.Column(db.String(8), index=False, unique=False, nullable=True)
    access_user = db.Column(db.String(32), unique=False, nullable=True)
    id_subject = db.Column(db.Integer, db.ForeignKey('Subject.id', ondelete='CASCADE'))

    order = ['id', 'login_user', 'pass_user', 'status_user', 'access_user', 'id_subject']

    pass_user = ''
    in_page = 30
    page = 0

    def __init__(self, login_user, status_user, access_user, id_subject):
        self.login_user = login_user
        self.status_user = status_user
        self.access_user = access_user
        self.id_subject = id_subject

    def __repr__(self):
        return "<User(login_user='%s', status_user='%s', access_user='%s')>" % (self.login_user,
                                                                                self.status_user,
                                                                                self.access_user)
