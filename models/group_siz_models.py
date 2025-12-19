from app import db


class GroupSiz(db.Model):
    __tablename__ = "GroupSiz"
    id = db.Column(db.Integer, primary_key=True)
    id_gender = db.Column(db.Integer, db.ForeignKey('STDGender.id', ondelete='CASCADE'))
    name_group_siz = db.Column(db.String(128), index=True, unique=False, nullable=True)
    access_status = db.Column(db.String(32), index=False, unique=False, nullable=True)

    order = ['id', 'id_gender', 'name_group_siz', 'access_status']

    in_page = 15
    page = 0

    def __init__(self, id_gender=None, name_group_siz=None, access_status=None):
        self.id_gender = id_gender
        self.name_group_siz = name_group_siz
        self.access_status = access_status

    def __repr__(self):
        return "<GroupSiz(id_gender='%s', name_group_siz='%s', access_status='%s')>" % (self.id_gender,
                                                                                        self.name_group_siz,
                                                                                        self.access_status)


class AllSiz(db.Model):
    __tablename__ = "AllSiz"
    id = db.Column(db.Integer, primary_key=True)
    id_gender_siz = db.Column(db.Integer, db.ForeignKey('STDGender.id', ondelete='CASCADE'))
    siz_name = db.Column(db.String(250), unique=False, nullable=True)
    ott = db.Column(db.String(120), unique=False, nullable=True)
    price = db.Column(db.FLOAT, unique=False, nullable=True)
    id_type = db.Column(db.Integer, db.ForeignKey('STDType.id', ondelete='CASCADE'))
    id_season = db.Column(db.Integer, db.ForeignKey('STDSeason.id', ondelete='CASCADE'))
    id_type_size = db.Column(db.Integer, db.ForeignKey('STDTypeSize.id', ondelete='CASCADE'))
    certificate = db.Column(db.String(60), unique=False, nullable=True)
    end_certificate = db.Column(db.Date(), unique=False, nullable=True)
    name_to_order = db.Column(db.String(120), unique=False, nullable=True)

    order = ['id', 'id_gender_siz', 'siz_name', 'ott', 'price', 'id_type', 'id_season', 'id_type_size',
             'certificate', 'certificate', 'end_certificate', 'name_to_order']

    list_tab_name = [{'id_gender_siz': 'Пол',
                      'siz_name': 'Наименование СИЗ',
                      'ott': 'ОТТ',
                      'price': 'Цена',
                      'id_type': 'ед. изм.',
                      'id_season': 'Сезон',
                      'id_type_size': 'Размерность',
                      'name_to_order': 'Наименование для годовой заявки'}]

    in_page = 25
    page = 0

    def __init__(self, id_gender_siz=None, siz_name=None, ott=None, price=None, id_type=None, id_season=None,
                 id_type_size=None, certificate=None, end_certificate=None, name_to_order=None):
        self.id_gender_siz = id_gender_siz
        self.siz_name = siz_name
        self.ott = ott
        self.price = price
        self.id_type = id_type
        self.id_season = id_season
        self.id_type_size = id_type_size
        self.certificate = certificate
        self.end_certificate = end_certificate
        self.name_to_order = name_to_order

    def __repr__(self):
        return "<AllSiz(id_gender_siz='%s', siz_name='%s', ott='%s')>" % (self.id_gender_siz,
                                                                          self.siz_name,
                                                                          self.ott)


class SizInGroup(db.Model):
    __tablename__ = "SizInGroup"
    id = db.Column(db.Integer, primary_key=True)
    id_group_siz = db.Column(db.Integer, db.ForeignKey('GroupSiz.id', ondelete='CASCADE'))
    order_get = db.Column(db.String(60), unique=False, nullable=True)
    paragraph = db.Column(db.String(60), unique=False, nullable=True)
    id_siz = db.Column(db.Integer, db.ForeignKey('AllSiz.id', ondelete='CASCADE'))
    quantity = db.Column(db.Integer, unique=False, nullable=True)
    term = db.Column(db.Integer, unique=False, nullable=True)

    order = ['id', 'id_group_siz', 'order_get', 'paragraph', 'id_siz', 'quantity', 'term']

    list_tab_name = [{'order_get': 'Основание',
                      'paragraph': '№ пункта',
                      'id_siz': 'Наименование СИЗ',
                      'quantity': 'Колич.',
                      'term': 'Срок'}]

    in_page = 25
    page = 0

    def __init__(self, id_group_siz=None, order_get=None, paragraph=None, id_siz=None, quantity=None, term=None):
        self.id_group_siz = id_group_siz
        self.order_get = order_get
        self.paragraph = paragraph
        self.id_siz = id_siz
        self.quantity = quantity
        self.term = term

    def __repr__(self):
        return "<SizInGroup(id_group_siz='%s', id_siz='%s')>" % (self.id_group_siz,
                                                                 self.id_siz)


class GroupSizToReplace(db.Model):
    __tablename__ = "GroupSizToReplace"
    id = db.Column(db.Integer, primary_key=True)
    id_siz = db.Column(db.Integer, db.ForeignKey('AllSiz.id', ondelete='CASCADE'))

    in_page = 25
    page = 0

    def __init__(self, id_siz=None):
        self.id_siz = id_siz

    def __repr__(self):
        return "<GroupSizToReplace(id_siz='%s')>" % self.id_siz


class ReplacementSiz(db.Model):
    __tablename__ = "ReplacementSiz"
    id = db.Column(db.Integer, primary_key=True)
    id_group_siz_replace = db.Column(db.Integer, db.ForeignKey('GroupSizToReplace.id', ondelete='CASCADE'))
    id_siz = db.Column(db.Integer, db.ForeignKey('AllSiz.id', ondelete='CASCADE'))

    in_page = 25
    page = 0

    def __init__(self, id_group_siz_replace=None, id_siz=None):
        self.id_group_siz_replace = id_group_siz_replace
        self.id_siz = id_siz

    def __repr__(self):
        return "<ReplacementSiz(id_group_siz_replace='%s', id_siz='%s')>" % (self.id_group_siz_replace,
                                                                             self.id_siz)


class STDType(db.Model):
    __tablename__ = "STDType"
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, type):
        self.type = type

    def __repr__(self):
        return "<STDType(type='%s')>" % self.type


class STDTypeSize(db.Model):
    __tablename__ = "STDTypeSize"
    id = db.Column(db.Integer, primary_key=True)
    type_size = db.Column(db.String(16), unique=True, nullable=False)

    def __init__(self, type_size):
        self.type_size = type_size

    def __repr__(self):
        return "<STDTypeSize(type_size='%s')>" % self.type_size


class STDSeason(db.Model):
    __tablename__ = "STDSeason"
    id = db.Column(db.Integer, primary_key=True)
    season = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, season):
        self.season = season

    def __repr__(self):
        return "<STDSeason(type='%s')>" % self.season
