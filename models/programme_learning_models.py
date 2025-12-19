from app import db


class ProgrammeLearning(db.Model):
    __tablename__ = "ProgrammeLearning"
    id = db.Column(db.Integer, primary_key=True)
    index_programme = db.Column(db.Integer, unique=False, nullable=True)
    name_programme = db.Column(db.String(500), unique=False, nullable=True)
    id_type_programme = db.Column(db.Integer, db.ForeignKey('STDTypeProgramme.id', ondelete='CASCADE'))
    id_kind_programme = db.Column(db.Integer, db.ForeignKey('STDKindProgramme.id', ondelete='CASCADE'))
    id_subject = db.Column(db.Integer, db.ForeignKey('Subject.id', ondelete='CASCADE'))
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'index_programme',
             'name_programme',
             'id_type_programme',
             'id_kind_programme',
             'id_subject']

    in_page = 50
    page = 0

    def __init__(self, index_programme=None, name_programme=None, id_type_programme=None,
                 id_kind_programme=None, id_subject=None, access_status='all'):
        self.index_programme = index_programme
        self.name_programme = name_programme
        self.id_type_programme = id_type_programme
        self.id_kind_programme = id_kind_programme
        self.id_subject = id_subject
        self.access_status = access_status

    def __repr__(self):
        return "<ProgrammeLearning(index_programme='%s', name_programme='%s')" % (self.index_programme,
                                                                                  self.name_programme)


class ListPositionInProgramme(db.Model):
    __tablename__ = "ListPositionInProgramme"
    id = db.Column(db.Integer, primary_key=True)
    id_programme_learning = db.Column(db.Integer, db.ForeignKey('ProgrammeLearning.id', ondelete='CASCADE'))
    id_div_position = db.Column(db.Integer, db.ForeignKey('DivPosition.id', ondelete='CASCADE'))

    order = ['id',
             'id_div_position']

    in_page = 25
    page = 0

    def __init__(self, id_programme_learning=None, id_div_position=None):
        self.id_programme_learning = id_programme_learning
        self.id_div_position = id_div_position

    def __repr__(self):
        return "<ListPositionInProgramme(id_programme_learning='%s'," \
               "id_div_position='%s')" % (self.id_programme_learning,
                                          self.id_div_position)


# class InstructionInProgramme(db.Model):
#     __tablename__ = "InstructionInProgramme"
#     id = db.Column(db.Integer, primary_key=True)
#     id_instruction = db.Column(db.Integer, db.ForeignKey('InstructionWPD.id', ondelete='CASCADE'))
#     id_programme = db.Column(db.Integer, db.ForeignKey('ProgrammeLearning.id', ondelete='CASCADE'))
#     time_in_lesson = db.Column(db.Integer, unique=False, nullable=True)
#     change_time = db.Column(db.Boolean, unique=False, default=True, nullable=True)
#
#     order = ['id',
#              'id_instruction',
#              'time_in_lesson',
#              'change_time']
#
#     in_page = 25
#     page = 0
#
#     def __init__(self, id_instruction=None, id_programme=None, time_in_lesson=None, change_time=True):
#         self.id_instruction = id_instruction
#         self.id_programme = id_programme
#         self.time_in_lesson = time_in_lesson
#         self.change_time = change_time
#
#     def __repr__(self):
#         return "<InstructionInThemeProgramme(id_instruction='%s', id_programme='%s')" % (self.id_instruction,
#                                                                                          self.id_programme)


class ThemeInProgramme(db.Model):
    __tablename__ = "ThemeInProgramme"
    id = db.Column(db.Integer, primary_key=True)
    id_programme_learning = db.Column(db.Integer, db.ForeignKey('ProgrammeLearning.id', ondelete='CASCADE'))
    id_std_theme_inst_wpd = db.Column(db.Integer, db.ForeignKey('STDThemeInstWPD.id', ondelete='CASCADE'))
    time_in_theme = db.Column(db.FLOAT, unique=False, nullable=True)

    order = ['id',
             'id_programme_learning',
             'id_std_theme_inst_wpd',
             'time_in_theme']

    list_tab_name = [{'id_programme_learning': 'Наименование программы',
                      'id_std_theme_inst_wpd': 'Тема обучения',
                      'time_in_theme': 'Часы'}]

    in_page = 25
    page = 0

    def __init__(self, id_programme_learning=None, id_std_theme_inst_wpd=None, time_in_theme=None):
        self.id_programme_learning = id_programme_learning
        self.id_std_theme_inst_wpd = id_std_theme_inst_wpd
        self.time_in_theme = time_in_theme

    def __repr__(self):
        return "<ThemeInProgramme(id_programme_learning='%s', id_std_theme_inst_wpd='%s')" % (self.id_programme_learning,
                                                                                              self.id_std_theme_inst_wpd)


class TimeInstructionInTheme(db.Model):
    __tablename__ = "TimeInstructionInTheme"
    id = db.Column(db.Integer, primary_key=True)
    id_instruction = db.Column(db.Integer, db.ForeignKey('InstructionWPD.id', ondelete='CASCADE'))
    id_theme_in_programme = db.Column(db.Integer, db.ForeignKey('ThemeInProgramme.id', ondelete='CASCADE'))
    time_in_lesson = db.Column(db.Integer, unique=False, nullable=True)
    change_time = db.Column(db.Boolean, unique=False, default=True, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'id_instruction',
             'id_theme_in_programme',
             'time_in_lesson',
             'change_time']

    in_page = 50
    page = 0

    def __init__(self, id_instruction=None, id_theme_in_programme=None, time_in_lesson=None, change_time=True,
                 access_status='all'):
        self.id_instruction = id_instruction
        self.id_theme_in_programme = id_theme_in_programme
        self.time_in_lesson = time_in_lesson
        self.change_time = change_time
        self.access_status = access_status

    def __repr__(self):
        return "<InstructionForDivPos(id_instruction='%s', id_theme_in_programme='%s')" % (self.id_instruction,
                                                                                           self.id_theme_in_programme)


class InstructionForDivPos(db.Model):
    __tablename__ = "InstructionForDivPos"
    id = db.Column(db.Integer, primary_key=True)
    id_instruction = db.Column(db.Integer, db.ForeignKey('InstructionWPD.id', ondelete='CASCADE'))
    id_div_position = db.Column(db.Integer, db.ForeignKey('DivPosition.id', ondelete='CASCADE'))
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'id_instruction',
             'id_div_position']

    in_page = 25
    page = 0

    def __init__(self, id_instruction=None, id_div_position=None, access_status=None):
        self.id_instruction = id_instruction
        self.id_div_position = id_div_position
        self.access_status = access_status

    def __repr__(self):
        return "<InstructionForDivPos(id_instruction='%s', id_div_position='%s')" % (self.id_instruction,
                                                                                     self.id_div_position)


class MemberCommissionProgramme(db.Model):
    __tablename__ = "MemberCommissionProgramme"
    id = db.Column(db.Integer, primary_key=True)
    id_member = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_role = db.Column(db.Integer, db.ForeignKey('STDRoleCommissionProgramme.id', ondelete='CASCADE'))
    id_programme_learning = db.Column(db.Integer, db.ForeignKey('ProgrammeLearning.id', ondelete='CASCADE'))

    order = ['id',
             'id_member',
             'id_role']

    def __init__(self, id_member=None, id_role=None, id_programme_learning=None):
        self.id_member = id_member
        self.id_role = id_role
        self.id_programme_learning = id_programme_learning

    def __repr__(self):
        return "<MemberCommissionProgramme(id_member='%s', id_role='%s')>" % (self.id_member,
                                                                              self.id_role)


class STDTypeProgramme(db.Model):
    __tablename__ = "STDTypeProgramme"
    id = db.Column(db.Integer, primary_key=True)
    type_programme = db.Column(db.String(12), unique=True, nullable=False)

    def __init__(self, type_programme):
        self.type_programme = type_programme

    def __repr__(self):
        return "<STDTypeProgramme(type_programme='%s')>" % self.type_programme


class STDKindProgramme(db.Model):
    __tablename__ = "STDKindProgramme"
    id = db.Column(db.Integer, primary_key=True)
    kind_programme = db.Column(db.String(12), unique=True, nullable=False)

    def __init__(self, kind_programme):
        self.kind_programme = kind_programme

    def __repr__(self):
        return "<STDKindProgramme(kind_programme='%s')>" % self.kind_programme


class STDRoleCommissionProgramme(db.Model):
    __tablename__ = "STDRoleCommissionProgramme"
    id = db.Column(db.Integer, primary_key=True)
    name_role = db.Column(db.String(48), unique=True, nullable=False)

    def __init__(self, name_role):
        self.name_role = name_role

    def __repr__(self):
        return "<STDRoleCommissionProgramme(name_role='%s')>" % self.name_role
