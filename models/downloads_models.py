from app import db


class LinkDownloads(db.Model):
    __tablename__ = "LinkDownloads"
    id = db.Column(db.Integer, primary_key=True)
    name_file = db.Column(db.String(250), index=False, unique=False, nullable=True)
    href_file = db.Column(db.String(250), index=False, unique=False, nullable=True)
    date_create = db.Column(db.Date(), unique=False, nullable=True)
    description = db.Column(db.String(250), index=False, unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    in_page = 30
    page = 0

    def __init__(self, name_file, href_file, date_create, description, access_status):
        self.name_file = name_file
        self.href_file = href_file
        self.date_create = date_create
        self.description = description
        self.access_status = access_status

    def __repr__(self):
        return "<LinkDownloads(name_file='%s', access_status='%s')>" % (self.name_file,
                                                                        self.access_status)
