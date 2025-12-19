from app import db


class InIkar(db.Model):
    __tablename__ = "InIkar"
    id = db.Column(db.Integer, primary_key=True)
    personnel_number = db.Column(db.String(32), unique=False, nullable=True)
    on_filtered = db.Column(db.Boolean)
    id_all_siz = db.Column(db.Integer, db.ForeignKey('AllSiz.id', ondelete='CASCADE'))
    id_certificate = db.Column(db.Integer, db.ForeignKey('Certificate.id', ondelete='CASCADE'))
    result_neural = db.Column(db.FLOAT, unique=False, nullable=True)
    siz_name_ikar = db.Column(db.String(500), unique=False, nullable=True)
    quantity_ikar = db.Column(db.Integer, unique=False, nullable=True)
    date_is_used_ikar = db.Column(db.Date(), unique=False, nullable=True)

    order = ['id', 'personnel_number', 'on_filtered', 'id_certificate', 'siz_name_ikar', 'id_all_siz',
             'result_neural', 'quantity_ikar', 'date_is_used_ikar']

    in_page = 25
    page = 0

    def __init__(self, personnel_number=None, on_filtered=None, id_all_siz=None, certificate=None,
                 siz_name_ikar=None, result_neural=None, quantity_ikar=None, date_is_used_ikar=None):
        self.personnel_number = personnel_number
        self.on_filtered = on_filtered
        self.id_all_siz = id_all_siz
        self.certificate = certificate
        self.siz_name_ikar = siz_name_ikar
        self.result_neural = result_neural
        self.quantity_ikar = quantity_ikar
        self.date_is_used_ikar = date_is_used_ikar

    def __repr__(self):
        return "<InIkar(personnel_number='%s'," \
               "id_all_siz='%s', siz_name_ikar='%s', date_is_used_ikar='%s')>" % (self.personnel_number,
                                                                                  self.id_all_siz,
                                                                                  self.siz_name_ikar,
                                                                                  self.date_is_used_ikar)


class Certificate(db.Model):
    __tablename__ = "Certificate"
    id = db.Column(db.Integer, primary_key=True)
    id_all_siz = db.Column(db.Integer, db.ForeignKey('AllSiz.id', ondelete='CASCADE'))
    certificate = db.Column(db.String(60), unique=False, nullable=True)
    date_begin = db.Column(db.Date(), unique=False, nullable=True)
    date_end = db.Column(db.Date(), unique=False, nullable=True)

    in_page = 25
    page = 0

    def __init__(self, id_all_siz=None, certificate=None, date_begin=None, date_end=None):
        self.id_all_siz = id_all_siz
        self.certificate = certificate
        self.date_begin = date_begin
        self.date_end = date_end

    def __repr__(self):
        return "<InIkar(id_all_siz='%s', certificate='%s')>" % (self.id_all_siz,
                                                                self.certificate)
