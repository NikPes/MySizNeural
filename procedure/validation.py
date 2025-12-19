# import string
import datetime as dt


def validation(data):
    valid = {}
    boo = True

    for item in data:
        if item['field']['type'] == 'dateField':
            try:
                dt.datetime.strptime(item['field']['item'], '%Y-%m-%d')
                boo = True
            except:
                valid.update({item['field']['name']: 'Не корректно введенная дата'})
                boo = False
        if item['field']['type'] == 'integer':
            if isinstance(item['field']['item'], int):
                boo = True
            # else:
            #     valid.update({item['field']['name']: 'Требуется ввести целое число'})
            #     boo = False
        if item['field']['type'] == 'float':
            pass
        if item['field']['type'] == 'string':
            string = str(item['field']['item']).strip()
            if len(string) == 0:
                valid.update({item['field']['name']: 'Не может быть пустым или состоять из пробелов'})
                boo = False
            elif len(string) < item['field']['min_len']:
                valid.update({item['field']['name']: 'Минимальная длина не менее: ' +
                                                     str(item['field']['min_len']) + ' символов'})
                boo = False
            elif item['field']['max_len'] < len(string):
                valid.update({item['field']['name']: 'Допустимая длина не более: ' +
                                                     str(item['field']['max_len']) + ' символов'})
                boo = False
    valid.update({'valid': boo})
    return valid
