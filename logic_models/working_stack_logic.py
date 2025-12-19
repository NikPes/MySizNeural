from app import db

from config import engine
import models.working_stack_models as stack_mod
from procedure.validation import validation


class ActionWorkingStack(stack_mod.WorkingStack):
    def add_working_key(self=stack_mod.WorkingStack):
        item = []
        respon = []
        field = ({'name': 'work_process_key', 'item': self.work_process_key, 'type': 'string', 'min_len': 1,
                  'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = stack_mod.WorkingStack.query.filter_by(work_process_key=self.work_process_key).count()
        if 0 < select:
            valid.update({'division': 'Ключ процесса уже существует'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        respon.append({'valid': valid})
        return respon
