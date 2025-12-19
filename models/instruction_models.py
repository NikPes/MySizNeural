from app import db


class InstructionWPD(db.Model):
    __tablename__ = "InstructionWPD"
    id = db.Column(db.Integer, primary_key=True)
    index_instruction = db.Column(db.String(256), unique=False, nullable=True)
    name_instruction = db.Column(db.String(500), unique=False, nullable=True)
    date_confirmation = db.Column(db.Date(), unique=False, nullable=True)
    id_type_instruction = db.Column(db.Integer, db.ForeignKey('STDTypeInstWPD.id', ondelete='CASCADE'))
    id_theme_instruction = db.Column(db.Integer, db.ForeignKey('STDThemeInstWPD.id', ondelete='CASCADE'))

    order = ['id', 'index_instruction', 'name_instruction', 'date_confirmation', 'id_type_instruction',
             'id_theme_instruction']

    in_page = 50
    page = 0

    def __init__(self, index_instruction=None, name_instruction=None, date_confirmation=None, id_type_instruction=None,
                 id_theme_instruction=None):
        self.index_instruction = index_instruction
        self.name_instruction = name_instruction
        self.date_confirmation = date_confirmation
        self.id_type_instruction = id_type_instruction
        self.id_theme_instruction = id_theme_instruction

    def __repr__(self):
        return "<InstructionWPD(index_instruction='%s', name_instruction='%s')" % (self.index_instruction,
                                                                                   self.name_instruction)


class QuestionInstruction(db.Model):
    __tablename__ = "QuestionInstruction"
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(500), unique=False, nullable=True)
    id_instruction = db.Column(db.Integer, db.ForeignKey('InstructionWPD.id', ondelete='CASCADE'))

    order = ['id', 'question', 'id_instruction']

    in_page = 50
    page = 0

    def __init__(self, question=None, id_instruction=None):
        self.question = question
        self.id_instruction = id_instruction

    def __repr__(self):
        return "<QuestionInstruction(question='%s', id_instruction='%s')" % (self.question,
                                                                             self.id_instruction)


class MemberInstructionCommission(db.Model):
    __tablename__ = "MemberInstructionCommission"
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
        return "<MemberInstructionCommission(id_working='%s', id_std_role='%s')" % (self.id_working,
                                                                                    self.id_std_role)


class JournalInstructionPWD(db.Model):
    __tablename__ = "JournalInstructionPWD"
    id = db.Column(db.Integer, primary_key=True)
    date_records = db.Column(db.Date(), unique=False, nullable=True)
    index_instruction = db.Column(db.String(120), unique=False, nullable=True)
    name_instruction = db.Column(db.String(500), unique=False, nullable=True)
    date_confirmation = db.Column(db.Date(), unique=False, nullable=True)
    date_plane_verification = db.Column(db.Date(), unique=False, nullable=True)
    accounting_person = db.Column(db.String(250), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id', 'date_records', 'name_instruction', 'index_instruction', 'date_confirmation',
             'date_plane_verification', 'accounting_person']

    in_page = 50
    page = 0

    def __init__(self, date_records=None, name_instruction=None, index_instruction=None, date_confirmation=None,
                 date_plane_verification=None, accounting_person=None, access_status=None):
        self.date_records = date_records
        self.name_instruction = name_instruction
        self.index_instruction = index_instruction
        self.date_confirmation = date_confirmation
        self.date_plane_verification = date_plane_verification
        self.accounting_person = accounting_person
        self.access_status = access_status

    def __repr__(self):
        return "<InstructionWPD(date_records='%s', index_instruction='%s'," \
               "name_instruction='%s')" % (self.date_records,
                                           self.index_instruction,
                                           self.name_instruction)


class STDTypeInstWPD(db.Model):
    __tablename__ = "STDTypeInstWPD"
    id = db.Column(db.Integer, primary_key=True)
    type_instruction_wpd = db.Column(db.String(8), unique=True, nullable=False)

    def __init__(self, type_instruction_wpd):
        self.type_instruction_wpd = type_instruction_wpd

    def __repr__(self):
        return "<STDTypeInstWPD(type_instruction_wpd='%s')>" % self.type_instruction_wpd


class STDThemeInstWPD(db.Model):
    __tablename__ = "STDThemeInstWPD"
    id = db.Column(db.Integer, primary_key=True)
    index_theme = db.Column(db.Integer, unique=False, nullable=True)
    theme_instruction = db.Column(db.String(250), unique=True, nullable=False)

    order = ['id', 'index_theme', 'theme_instruction']

    list_tab_name = [{'index_theme': 'Порядковый номер',
                      'theme_instruction': 'Стандартная тема для инструкции'}]

    def __init__(self, index_theme=None, theme_instruction=None):
        self.index_theme = index_theme
        self.theme_instruction = theme_instruction

    def __repr__(self):
        return "<STDThemeInstWPD(theme_instruction='%s')>" % self.theme_instruction


class STDRoleListInstruction(db.Model):
    __tablename__ = "STDRoleListInstruction"
    id = db.Column(db.Integer, primary_key=True)
    role_list_instruction = db.Column(db.String(12), unique=True, nullable=False)

    def __init__(self, role_list_instruction):
        self.role_list_instruction = role_list_instruction

    def __repr__(self):
        return "<STDRoleListInstruction(role_list_instruction='%s')>" % self.role_list_instruction
