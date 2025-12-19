from app import db


class WorkingStack(db.Model):
    __tablename__ = "WorkingStack"
    id = db.Column(db.Integer, primary_key=True)
    work_process_key = db.Column(db.String(32), index=False, unique=False, nullable=True)
    work_process_status = db.Column(db.String(32), index=False, unique=False, nullable=True)
    process_date = db.Column(db.DateTime(), unique=False, nullable=True)

    in_page = 25
    page = 0

    def __init__(self, work_process_key=None, process_date=None, work_process_status=None):
        self.work_process_key = work_process_key
        self.work_process_status = work_process_status
        self.process_date = process_date

    def __repr__(self):
        return "<WorkingStack(work_process_key='%s', work_process_status='%s')" % (self.work_process_key,
                                                                                   self.work_process_status)
