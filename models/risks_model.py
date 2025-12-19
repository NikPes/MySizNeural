from app import db


class ThemeRisksList(db.Model):
    __tablename__ = "ThemeRisksList"
    id = db.Column(db.Integer, primary_key=True)
    index_theme_risks_list = db.Column(db.String(24), unique=False, nullable=True)
    name_theme_risks_list = db.Column(db.String(500), unique=False, nullable=True)
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'index_theme_risks_list',
             'name_theme_risks_list']

    list_tab_name = [{'index_theme_risks_list': 'Индекс темы',
                      'name_theme_risks_list': 'Наименование темы'}]

    in_page = 20
    page = 0

    def __init__(self, index_theme_risks_list=None, name_theme_risks_list=None, access_status='all'):
        self.index_theme_risks_list = index_theme_risks_list
        self.name_theme_risks_list = name_theme_risks_list
        self.access_status = access_status

    def __repr__(self):
        return "<ThemeRisksList(index_theme_risks_list='%s', name_theme_risks_list='%s')" % (self.index_theme_risks_list,
                                                                                             self.name_theme_risks_list)


class RisksList(db.Model):
    __tablename__ = "RisksList"
    id = db.Column(db.Integer, primary_key=True)
    id_theme_risks = db.Column(db.Integer, db.ForeignKey('ThemeRisksList.id', ondelete='CASCADE'))
    index_risks_list = db.Column(db.String(24), unique=False, nullable=True)
    name_risks_list = db.Column(db.String(500), unique=False, nullable=True)

    order = ['id',
             'index_risks_list',
             'name_risks_list']

    list_tab_name = [{'index_risks_list': 'Индекс риска',
                      'name_risks_list': 'Наименование опасности'}]

    in_page = 50
    page = 0

    def __init__(self, id_theme_risks=None, index_risks_list=None, name_risks_list=None):
        self.id_theme_risks = id_theme_risks
        self.index_risks_list = index_risks_list
        self.name_risks_list = name_risks_list

    def __repr__(self):
        return "<RisksList(index_risks_list='%s', name_risks_list='%s')" % (self.index_risks_list,
                                                                            self.name_risks_list)


class RisksListEvent(db.Model):
    __tablename__ = "RisksListEvent"
    id = db.Column(db.Integer, primary_key=True)
    id_risks_list = db.Column(db.Integer, db.ForeignKey('RisksList.id', ondelete='CASCADE'))
    index_dangerous_event = db.Column(db.String(24), unique=False, nullable=True)
    name_dangerous_event = db.Column(db.String(500), unique=False, nullable=True)
    name_source_danger = db.Column(db.String(500), unique=False, nullable=True)
    consequences = db.Column(db.String(500), unique=False, nullable=True)
    severity_damage = db.Column(db.Integer, db.ForeignKey('STDWeightingFactor.id', ondelete='CASCADE'))
    probability_occurrence = db.Column(db.Integer, db.ForeignKey('STDWeightingFactor.id', ondelete='CASCADE'))
    value_risk_indicator = db.Column(db.Integer, unique=False, nullable=True)
    level_professional_risk = db.Column(db.Integer, db.ForeignKey('STDLevelRisk.id', ondelete='CASCADE'))
    risk_acceptability = db.Column(db.Integer, db.ForeignKey('STDRiskAcceptability.id', ondelete='CASCADE'))
    existing_measures = db.Column(db.String(1000), unique=False, nullable=True)

    order = ['id',
             'index_dangerous_event',
             'name_dangerous_event',
             'name_source_danger',
             'consequences',
             'severity_damage',
             'probability_occurrence',
             'value_risk_indicator',
             'level_professional_risk',
             'risk_acceptability',
             'existing_measures']

    list_tab_name = [{'index_dangerous_event': 'Индекс события',
                      'name_dangerous_event': 'Опасное событие',
                      'consequences': 'Последствия',
                      'severity_damage': 'Тяжесть ущерба',
                      'probability_occurrence': 'Вероятность возникновения',
                      'value_risk_indicator': 'Расчетный показатель риска',
                      'level_professional_risk': 'Уровень профессионального риска',
                      'risk_acceptability': 'Приемлемость профессионального риска',
                      'existing_measures': 'Существующие решения'}]

    in_page = 50
    page = 0

    def __init__(self, id_risks_list=None, index_dangerous_event=None, name_dangerous_event=None,
                 name_source_danger=None, consequences=None, severity_damage=None, probability_occurrence=None,
                 value_risk_indicator=None, level_professional_risk=None, risk_acceptability=None,
                 existing_measures=None):
        self.id_risks_list = id_risks_list
        self.index_dangerous_event = index_dangerous_event
        self.name_dangerous_event = name_dangerous_event
        self.name_source_danger = name_source_danger
        self.consequences = consequences
        self.severity_damage = severity_damage
        self.probability_occurrence = probability_occurrence
        self.value_risk_indicator = value_risk_indicator
        self.level_professional_risk = level_professional_risk
        self.risk_acceptability = risk_acceptability
        self.existing_measures = existing_measures

    def __repr__(self):
        return "<RisksListEvent(index_dangerous_event='%s', name_dangerous_event='%s')" % (self.index_dangerous_event,
                                                                                           self.name_dangerous_event)

class EventForDivPos(db.Model):
    __tablename__ = "EventForDivPos"
    id = db.Column(db.Integer, primary_key=True)
    id_event = db.Column(db.Integer, db.ForeignKey('RisksListEvent.id', ondelete='CASCADE'))
    id_div_position = db.Column(db.Integer, db.ForeignKey('DivPosition.id', ondelete='CASCADE'))
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'id_event',
             'id_div_position']

    in_page = 25
    page = 0

    def __init__(self, id_event=None, id_div_position=None, access_status=None):
        self.id_event = id_event
        self.id_div_position = id_div_position
        self.access_status = access_status

    def __repr__(self):
        return "<EventForDivPos(id_event='%s', id_div_position='%s')" % (self.id_event,
                                                                         self.id_div_position)


class MemberCommissionRisk(db.Model):
    __tablename__ = "MemberCommissionRisk"
    id = db.Column(db.Integer, primary_key=True)
    id_member = db.Column(db.Integer, db.ForeignKey('Working.id', ondelete='CASCADE'))
    id_role = db.Column(db.Integer, db.ForeignKey('STDRoleCommissionProgramme.id', ondelete='CASCADE'))
    access_status = db.Column(db.String(32), unique=False, nullable=True)

    order = ['id',
             'id_member',
             'id_role']

    list_tab_name = [{'id_member': 'Фамилия И.О.',
                      'id_role': 'Что утверждает'}]

    in_page = 10
    page = 0

    def __init__(self, id_member=None, id_role=None, access_status=None):
        self.id_member = id_member
        self.id_role = id_role
        self.access_status = access_status

    def __repr__(self):
        return "<MemberCommissionRisk(id_member='%s', id_role='%s')>" % (self.id_member,
                                                                              self.id_role)


class STDRoleCommissionRisk(db.Model):
    __tablename__ = "STDRoleCommissionRisk"
    id = db.Column(db.Integer, primary_key=True)
    name_role = db.Column(db.String(48), unique=True, nullable=False)

    def __init__(self, name_role):
        self.name_role = name_role

    def __repr__(self):
        return "<STDRoleCommissionRisk(name_role='%s')>" % self.name_role


class STDWeightingFactor(db.Model):
    __tablename__ = "STDWeightingFactor"
    id = db.Column(db.Integer, primary_key=True)
    weighting_factor = db.Column(db.Integer, unique=False, nullable=True)

    order = ['id',
             'weighting_factor']

    list_tab_name = [{'weighting_factor': 'Весовой коэффициент'}]

    in_page = 50
    page = 0

    def __init__(self, weighting_factor=None):
        self.weighting_factor = weighting_factor

    def __repr__(self):
        return "<STDWeightingFactor(weighting_factor='%s')" % (self.weighting_factor)


class STDLevelRisk(db.Model):
    __tablename__ = "STDLevelRisk"
    id = db.Column(db.Integer, primary_key=True)
    level_risk = db.Column(db.String(12), unique=False, nullable=True)

    order = ['id',
             'level_risk']

    list_tab_name = [{'level_risk': 'Уровень профессианального риска'}]

    in_page = 50
    page = 0

    def __init__(self, level_risk=None):
        self.level_risk = level_risk

    def __repr__(self):
        return "<STDLevelRisk(level_risk='%s')" % (self.level_risk)


class STDRiskAcceptability(db.Model):
    __tablename__ = "STDRiskAcceptability"
    id = db.Column(db.Integer, primary_key=True)
    risk_acceptability = db.Column(db.String(12), unique=False, nullable=True)

    order = ['id',
             'risk_acceptability']

    list_tab_name = [{'risk_acceptability': 'Приемлемость риска'}]

    in_page = 50
    page = 0

    def __init__(self, risk_acceptability=None):
        self.risk_acceptability = risk_acceptability

    def __repr__(self):
        return "<STDRiskAcceptability(risk_acceptability='%s')" % (self.risk_acceptability)