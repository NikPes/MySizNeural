from app import db
from flask_login import current_user
from sqlalchemy import or_, and_

import models.neural_models as neural_mod
import procedure.neural_working as neural_work
import procedure.neural_keras as neural_keras
import models.group_siz_models as siz_mod
import models.working_models as work_mod
import logic_models.working_logic as work_log
import models.division_models as div_mod
import models.in_ikar_models as ikar_mod
from procedure.validation import validation
import procedure.construct_drop as drop

progress_neural_logic = 0


def progress(rows, index):
    global progress_neural_logic
    progress_neural_logic = round(100 / rows * index)


class ActionNeuralLayer(neural_mod.NeuralLayer):
    def get_head_name(self=neural_mod.NeuralLayer):
        list_tab_name = [{'name_layer': 'Группа СИЗ Neural Network'}]
        return self.order, list_tab_name

    def get_data_list(self=neural_mod.NeuralLayer):
        data = []
        select = self.query.order_by(self.name_layer.asc()).limit(self.in_page).offset(self.page *
                                                                                       self.in_page).all()
        count = self.query.count()
        for item in select:
            data.append({'id': item.id, 'name_layer': item.name_layer})
        return self.order, data, count

    def get_to_add(self=neural_mod.NeuralLayer):
        drop_field = []
        def_drop = []
        list_tab_name = [{'name_layer': 'Название группы'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'name_layer': 'inputField'}]
        data = [{'id': -1, 'name_layer': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def add_record(self=neural_mod.NeuralLayer):
        item = []
        field = ({'name': 'name_layer', 'item': self.name_layer, 'type': 'string',
                  'min_len': 3, 'max_len': 32})
        item.append({'field': field})
        valid = validation(item)
        select = neural_mod.NeuralLayer.query.filter_by(name_layer=self.name_layer).count()
        if select > 0:
            valid.update({'name_layer': 'Такое наименование уже есть'})
            valid.update({'valid': False})
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]


class ActionNeuralLearn(neural_mod.NeuralLearn):
    def get_head_name(self=neural_mod.NeuralLearn):
        list_tab_name = [{'input_name_siz': 'Входное наименование СИЗ',
                          'id_out_name_siz': 'Ожидаемое наименование СИЗ'}]
        return self.order, list_tab_name

    def get_data_list(self=neural_mod.NeuralLearn, id_master=None):
        data = []
        select = self.query.order_by(self.input_name_siz.asc()). \
            filter_by(id_layer=id_master).limit(self.in_page).offset(self.page *
                                                                     self.in_page).all()
        count = self.query.filter_by(id_layer=id_master).count()
        for item in select:
            if siz_mod.AllSiz.query.filter_by(id=item.id_out_name_siz).first():
                all_siz = siz_mod.AllSiz.query.filter_by(id=item.id_out_name_siz).first()
            else:
                all_siz = siz_mod.AllSiz.query.first()
            data.append({'id': item.id,
                         'input_name_siz': item.input_name_siz,
                         'id_out_name_siz': '(' + work_log.ActionSTDGender.get_gender(id_item=all_siz.id_gender_siz) +
                                            ') ' + all_siz.siz_name + ' (ОТТ: "' + all_siz.ott + '")'})
        return self.order, data, count

    def get_to_add(self=neural_mod.NeuralLearn):
        list_tab_name = [{'input_name_siz': 'Наименование из ИКАР',
                          'id_out_name_siz': 'Стандартное СИЗ'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'input_name_siz': 'inputField',
                       'id_out_name_siz': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('NeuralLearn', -1)
        data = [{'id': -1,
                 'input_name_siz': '',
                 'id_out_name_siz': ''}]
        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def add_learn(self=neural_mod.NeuralLearn):
        item = []
        field = ({'name': 'input_name_siz', 'item': self.input_name_siz, 'type': 'string',
                  'min_len': 3, 'max_len': 512})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.add(self)
            db.session.commit()
        return [{'valid': valid}]

    def get_to_edit(self=neural_mod.NeuralLearn, id_edit=None):
        select = self.query.filter_by(id=id_edit).first()
        list_tab_name = [{'input_name_siz': 'Наименование из ИКАР',
                          'id_out_name_siz': 'Стандартное СИЗ'}]
        # type of field: inputField, checkList, dropField, dateField
        type_field = [{'input_name_siz': 'inputField',
                       'id_out_name_siz': 'dropField'}]
        drop_field, def_drop = drop.generate_drop('NeuralLearn', id_edit)
        all_siz = siz_mod.AllSiz.query.filter_by(id=select.id_out_name_siz).first()
        data = [{'id': select.id,
                 'input_name_siz': select.input_name_siz,
                 'id_out_name_siz': all_siz.id}]

        # 'id_out_name_siz': '(' + work_log.ActionSTDGender.get_gender(id_item=all_siz.id_gender_siz) +
        # ') ' + all_siz.siz_name + ' (ОТТ: "' + all_siz.ott + '")'

        return self.order, data, list_tab_name, type_field, drop_field, def_drop

    def edit_neural_learn(self=neural_mod.NeuralLearn):
        item = []
        field = ({'name': 'neural_key_word', 'item': self.input_name_siz,
                  'type': 'string', 'min_len': 3, 'max_len': 250})
        item.append({'field': field})
        valid = validation(item)
        if valid['valid'] is True:
            db.session.commit()
        return [{'valid': valid}]


def action_training_neural():
    neural_keras.neural_learn()
    # neural_work.clear_table_neural()
    # layer_network = neural_work.LayerNeuralNetwork()
    #
    # count = 0
    # for item in neural_mod.NeuralLayer.query.all():
    #     layer_network.dict_network_layer[item.id] = neural_work.NeuralNetwork()
    #     count += 1
    #
    # loop = 1
    # for key_layer, item_layer in layer_network.dict_network_layer.items():
    #     loop += 1
    #     progress(count, loop)
    #     item_layer.create_new_network(key_layer)
    #     item_layer.learning_network(key_layer)
    #     item_layer.save_network()

    global progress_neural_logic
    progress_neural_logic = 100
    return False


def action_recognize_siz():
    global progress_neural_logic
    neural_keras.predict_siz()
    # if current_user.status_user == 'root':
    #     select = work_mod.Working.query.all()
    #
    #     select_count = work_mod.Working.query.count()
    # else:
    #     access = current_user.access_user
    #     select = work_mod.Working.query. \
    #         join(div_mod.Division, work_mod.Working.id_division == div_mod.Division.id). \
    #         filter(or_(div_mod.Division.access_status == access,
    #                    div_mod.Division.access_status == 'all')).all()
    #     select_count = work_mod.Working.query. \
    #         join(div_mod.Division, work_mod.Working.id_division == div_mod.Division.id). \
    #         filter(or_(div_mod.Division.access_status == access,
    #                    div_mod.Division.access_status == 'all')).count()
    #
    # for working in select:
    #     select_ikar = ikar_mod.InIkar.query.filter_by(personnel_number=working.personnel_number).all()
    #     for item in select_ikar:
    #         item.id_all_siz = None
    #         item.on_filtered = None
    #         item.result_neural = None
    # db.session.commit()
    #
    # layer_network = neural_work.LayerNeuralNetwork()
    # for item in neural_mod.NeuralLayer.query.all():
    #     layer_network.dict_network_layer[item.id] = neural_work.NeuralNetwork()
    #
    # for key_layer, item_layer in layer_network.dict_network_layer.items():
    #     item_layer.load_network(key_layer)
    #     index = 0
    #     summ = 0
    #     sum_ikar = 0
    #     for working in select:
    #         progress(select_count, index)
    #         index += 1
    #         if working.personnel_number:
    #             select_ikar = ikar_mod.InIkar.query.filter_by(personnel_number=working.personnel_number).all()
    #             for ikar in select_ikar:
    #                 sum_ikar += 1
    #                 id_std_siz, max_result = item_layer.recognize(ikar.siz_name_ikar)
    #                 if id_std_siz == 'Neural Network is not learning':
    #                     return 'Neural Network is not learning'
    #                 id_certificate = None
    #                 if id_std_siz:
    #                     if ikar_mod.Certificate.query.filter_by(id_all_siz=id_std_siz).first():
    #                         certificate = ikar_mod.Certificate.query.filter_by(id_all_siz=id_std_siz).first()
    #                         id_certificate = certificate.id
    #                     summ += 1
    #                     ikar.id_all_siz = int(id_std_siz) if id_std_siz else id_std_siz
    #                     ikar.on_filtered = True
    #                     ikar.certificate = int(id_certificate) if id_certificate else id_certificate
    #                     ikar.result_neural = max_result
    #                     db.session.add(ikar)
    #         db.session.commit()
    #     print(summ, index, sum_ikar)
    progress_neural_logic = 100
    return False
