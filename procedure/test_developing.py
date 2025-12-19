import time


class GetTimeDelta(object):
    def __init__(self, action='begin'):
        self.action = action
        if action == 'begin':
            self.begin_action()
    time_begin = 0

    def begin_action(self):
        self.time_begin = time.time()

    def end_time(self):
        delta_time = time.time() - self.time_begin
        print(delta_time)
