from app import db


class Working(db.Model):
    __tablename__ = "Working"
    id = db.Column(db.Integer, primary_key=True)
    fio = db.Column(db.String(100), unique=False, nullable=False)
    id_division = db.Column(db.Integer, db.ForeignKey('Division.id', ondelete='CASCADE'))
    id_financially_responsible_division = db.Column(db.Integer, unique=False, nullable=True)
    id_electric = db.Column(db.Integer, db.ForeignKey('STDElectric.id', ondelete='CASCADE'))
    id_rating = db.Column(db.Integer, db.ForeignKey('STDRating.id', ondelete='CASCADE'))
    personnel_number = db.Column(db.String(32), unique=False, nullable=True)
    id_gender_working = db.Column(db.Integer, db.ForeignKey('STDGender.id', ondelete='CASCADE'))
    date_begin = db.Column(db.Date(), unique=False, nullable=True)
    date_change = db.Column(db.Date(), unique=False, nullable=True)
    id_winter_clothes = db.Column(db.Integer, db.ForeignKey('STDClothes.id', ondelete='CASCADE'))
    id_summer_clothes = db.Column(db.Integer, db.ForeignKey('STDClothes.id', ondelete='CASCADE'))
    id_winter_footwear = db.Column(db.Integer, db.ForeignKey('STDFootwear.id', ondelete='CASCADE'))
    id_summer_footwear = db.Column(db.Integer, db.ForeignKey('STDFootwear.id', ondelete='CASCADE'))
    id_head_size = db.Column(db.Integer, db.ForeignKey('STDHead.id', ondelete='CASCADE'))
    id_gas_mask_size = db.Column(db.Integer, db.ForeignKey('STDGasMask.id', ondelete='CASCADE'))
    id_mask_size = db.Column(db.Integer, db.ForeignKey('STDMask.id', ondelete='CASCADE'))
    id_mittens = db.Column(db.Integer, db.ForeignKey('STDMittens.id', ondelete='CASCADE'))
    id_gloves = db.Column(db.Integer, db.ForeignKey('STDGloves.id', ondelete='CASCADE'))

    order = ['id', 'fio', 'id_division', 'id_position', 'id_electric', 'id_rating',
             'personnel_number', 'id_financially_responsible_division', 'id_gender_working', 'date_begin',
             'date_change', 'id_winter_clothes', 'id_summer_clothes', 'id_winter_footwear', 'id_summer_footwear',
             'id_head_size', 'id_gas_mask_size', 'id_mask_size', 'id_mittens', 'id_gloves']

    in_page = 50
    page = 0

    def __init__(self, fio=None, id_division=None, id_electric=None, id_rating=None, personnel_number=None,
                 id_gender_working=None, date_begin=None,
                 date_change=None, id_winter_clothes=None, id_summer_clothes=None, id_winter_footwear=None,
                 id_summer_footwear=None, id_head_size=None, id_gas_mask_size=None, id_mask_size=None,
                 id_mittens=None, id_gloves=None, id_financially_responsible_division=None):
        self.fio = fio
        self.id_division = id_division
        self.id_financially_responsible_division = id_financially_responsible_division
        self.id_electric = id_electric
        self.id_rating = id_rating
        self.personnel_number = personnel_number
        self.id_gender_working = id_gender_working
        self.date_begin = date_begin
        self.date_change = date_change
        self.id_winter_clothes = id_winter_clothes
        self.id_summer_clothes = id_summer_clothes
        self.id_winter_footwear = id_winter_footwear
        self.id_summer_footwear = id_summer_footwear
        self.id_head_size = id_head_size
        self.id_gas_mask_size = id_gas_mask_size
        self.id_mask_size = id_mask_size
        self.id_mittens = id_mittens
        self.id_gloves = id_gloves

    def __repr__(self):
        return "<Working(fio='%s', personnel_number='%s')>" % (self.fio, self.personnel_number)


class WorkingPosition(db.Model):
    __tablename__ = "WorkingPosition"
    id = db.Column(db.Integer, primary_key=True)
    id_working = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_all_position = db.Column(db.Integer, db.ForeignKey('AllPosition.id', ondelete='CASCADE'))
    exam_date = db.Column(db.Date(), unique=False, nullable=True)
    id_type_commission = db.Column(db.Integer, db.ForeignKey('STDTypeExamCommission.id', ondelete='CASCADE'))

    order = ['id', 'id_all_position', 'exam_date', 'id_type_commission']

    in_page = 10
    page = 0

    def __init__(self, id_working=None, id_all_position=None, exam_date=None, id_type_commission=None):
        self.id_working = id_working
        self.id_all_position = id_all_position
        self.exam_date = exam_date
        self.id_type_commission = id_type_commission

    def __repr__(self):
        return "<WorkingPosition(id_working='%s'," \
               "id_all_position='%s')>" % (self.id_working,
                                           self.id_all_position)


class STDTypeExamCommission(db.Model):
    __tablename__ = "STDTypeExamCommission"
    id = db.Column(db.Integer, primary_key=True)
    type_commission = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, type_commission=None):
        self.type_commission = type_commission

    def __repr__(self):
        return "<STDTypeExamCommission(type_commission='%s')>" % self.type_commission


class MemberCommissionExamGraphics(db.Model):
    __tablename__ = "MemberCommissionExamGraphics"
    id = db.Column(db.Integer, primary_key=True)
    id_working = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_std_role = db.Column(db.Integer, db.ForeignKey('STDRoleListInstruction.id', ondelete='CASCADE'))
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id', 'id_working', 'id_std_role', 'access_status']

    in_page = 50
    page = 0

    def __init__(self, id_working=None, id_std_role=None, access_status='all'):
        self.id_working = id_working
        self.id_std_role = id_std_role
        self.access_status = access_status

    def __repr__(self):
        return "<MemberCommissionExamGraphics(id_working='%s', id_std_role='%s')" % (self.id_working,
                                                                                     self.id_std_role)


class STDRoleListCommissionExam(db.Model):
    __tablename__ = "STDRoleListCommissionExam"
    id = db.Column(db.Integer, primary_key=True)
    role_list = db.Column(db.String(12), unique=True, nullable=False)

    def __init__(self, role_list):
        self.role_list = role_list

    def __repr__(self):
        return "<STDRoleListCommissionExam(role_list='%s')>" % self.role_list


class STDGender(db.Model):
    __tablename__ = "STDGender"
    id = db.Column(db.Integer, primary_key=True)
    gender = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, gender=None):
        self.gender = gender

    def __repr__(self):
        return "<STDGender(gender='%s')>" % self.gender


class STDElectric(db.Model):
    __tablename__ = "STDElectric"
    id = db.Column(db.Integer, primary_key=True)
    electric = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, electric):
        self.electric = electric

    def __repr__(self):
        return "<STDElectric(electric='%s')>" % self.electric


class STDRating(db.Model):
    __tablename__ = "STDRating"
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, rating):
        self.rating = rating

    def __repr__(self):
        return "<STDRating(rating='%s')>" % self.rating


class STDClothes(db.Model):
    __tablename__ = "STDClothes"
    id = db.Column(db.Integer, primary_key=True)
    size_clothes = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, size_clothes):
        self.size_clothes = size_clothes

    def __repr__(self):
        return "<STDClothes(size_clothes='%s')>" % self.size_clothes


class STDFootwear(db.Model):
    __tablename__ = "STDFootwear"
    id = db.Column(db.Integer, primary_key=True)
    size_footwear = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, size_footwear):
        self.size_footwear = size_footwear

    def __repr__(self):
        return "<STDFootwear(size_footwear='%s')>" % self.size_footwear


class STDHead(db.Model):
    __tablename__ = "STDHead"
    id = db.Column(db.Integer, primary_key=True)
    size_head = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, size_head):
        self.size_head = size_head

    def __repr__(self):
        return "<STDHead(size_head='%s')>" % self.size_head


class STDGasMask(db.Model):
    __tablename__ = "STDGasMask"
    id = db.Column(db.Integer, primary_key=True)
    size_gas_mask = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, size_gas_mask):
        self.size_gas_mask = size_gas_mask

    def __repr__(self):
        return "<STDGasMask(size_gas_mask='%s')>" % self.size_gas_mask


class STDMask(db.Model):
    __tablename__ = "STDMask"
    id = db.Column(db.Integer, primary_key=True)
    size_mask = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, size_mask):
        self.size_mask = size_mask

    def __repr__(self):
        return "<STDMask(size_mask='%s')>" % self.size_mask


class STDMittens(db.Model):
    __tablename__ = "STDMittens"
    id = db.Column(db.Integer, primary_key=True)
    size_mittens = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, size_mittens):
        self.size_mittens = size_mittens

    def __repr__(self):
        return "<STDMittens(size_mittens='%s')>" % self.size_mittens


class STDGloves(db.Model):
    __tablename__ = "STDGloves"
    id = db.Column(db.Integer, primary_key=True)
    size_gloves = db.Column(db.String(32), unique=True, nullable=False)

    def __init__(self, size_gloves):
        self.size_gloves = size_gloves

    def __repr__(self):
        return "<STDGloves(size_gloves='%s')>" % self.size_gloves
