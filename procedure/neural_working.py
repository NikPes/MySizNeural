from config import engine
import random
import math
from copy import deepcopy
from sqlalchemy import and_

from app import db, app

import models.neural_models as neural_mod
import models.group_siz_models as siz_mod


class LayerNeuralNetwork:
    def __init__(self,
                 len_network_layer=0,
                 dict_network_layer=None):
        if dict_network_layer is None:
            dict_network_layer = {}

        self.len_network_layer = len_network_layer
        self.dict_network_layer = dict_network_layer

    def create_network_layer(self):

        for layer in neural_mod.NeuralLayer.query.all():
            network_neuron = NeuralNetwork()
            self.dict_network_layer[layer.id] = network_neuron

        for key, layer in self.dict_network_layer.items():
            layer.create_new_network(key)
            layer.learning_network(key)
            layer.save_network(key)


class NeuralNetwork:
    def __init__(self,
                 len_hidden_layer=1,
                 learn_cycles=200,
                 learning_speed=0.04,
                 count_word_key=0,
                 count_out_designation=0,
                 dict_neural_layer=None,
                 neural_is_learn=False):
        if dict_neural_layer is None:
            dict_neural_layer = {}

        self.len_hidden_layer = len_hidden_layer + 1
        self.learn_cycles = learn_cycles
        self.learning_speed = learning_speed
        self.count_word_key = count_word_key
        self.count_out_designation = count_out_designation
        self.dict_neural_layer = dict_neural_layer
        self.neural_is_learn = neural_is_learn

    def learning_network(self, id_layer=None):
        nural_is_learn = neural_mod.NeuralSettings.query.filter_by(key='neural_network_is_learn').first()
        nural_is_learn.settings = 'False'
        db.session.add(nural_is_learn)
        db.session.commit()
        cycles = neural_mod.NeuralSettings.query.filter_by(key='learn_cycles').first()
        self.learn_cycles = int(cycles.settings)
        speed = neural_mod.NeuralSettings.query.filter_by(key='learning_speed').first()
        self.learning_speed = float(speed.settings)

        learn_to_neural = {}
        select_learn = neural_mod.NeuralLearn.query.filter_by(id_layer=id_layer).all()
        for item in select_learn:
            learn_to_neural[item.id_out_name_siz] = item.input_name_siz

        min_error = 100
        min_cycles = 0
        speed_learn = self.learning_speed
        boo = True
        for loop in range(1, self.learn_cycles, 1):
            if boo:
                speed_learn = speed_learn * 2
                boo = False
            else:
                speed_learn = speed_learn / 2
                boo = True
            error_in_cycles = 0

            learn_shuffle = list(learn_to_neural.items())
            random.shuffle(learn_shuffle)
            for out_name, input_name in learn_to_neural.items():
                self.recognize_learn(input_name)
                for key, select_neuron in self.dict_neural_layer[self.len_hidden_layer].items():
                    if select_neuron.out_result > 0 and select_neuron.id_siz != out_name:
                        error_neuron = select_neuron.out_result - 0
                        if select_neuron.out_result > 0.2:
                            error_in_cycles += 1
                        select_neuron.learning(self.dict_neural_layer, error_neuron, speed_learn)
                    if select_neuron.out_result < 1 and select_neuron.id_siz == out_name:
                        error_neuron = select_neuron.out_result - 1
                        if select_neuron.out_result < 0.8:
                            error_in_cycles += 1
                        select_neuron.learning(self.dict_neural_layer, error_neuron, speed_learn)
            if min_error > error_in_cycles:
                min_error = error_in_cycles
                min_cycles = loop
            if loop > (self.learn_cycles-2):
                print(id_layer, '\nцикл: ', loop, 'ошибок: ', error_in_cycles, 'минимум: ', min_error, 'при: ', min_cycles)

        nural_is_learn = neural_mod.NeuralSettings.query.filter_by(key='neural_network_is_learn').first()
        nural_is_learn.settings = 'True'
        db.session.add(nural_is_learn)
        db.session.commit()
        self.neural_is_learn = True

    def recognize_learn(self, designation):
        for key, calculate_input_neuron in self.dict_neural_layer[0].items():
            calculate_input_neuron.search_key(designation)

        for num_layer in range(1, self.len_hidden_layer + 1, 1):
            for key, select_neuron in self.dict_neural_layer[num_layer].items():
                select_neuron.calculate_activation(self.dict_neural_layer)

    def recognize(self, designation):
        for key, calculate_input_neuron in self.dict_neural_layer[0].items():
            calculate_input_neuron.search_key(designation)

        for num_layer in range(1, self.len_hidden_layer + 1, 1):
            for key, select_neuron in self.dict_neural_layer[num_layer].items():
                select_neuron.calculate_activation(self.dict_neural_layer)

        max_result = 0
        max_id_siz = None
        for key, select_neuron in self.dict_neural_layer[self.len_hidden_layer].items():
            if select_neuron.out_result > 0.8:
                max_result = select_neuron.out_result
                max_id_siz = select_neuron.id_siz
        return max_id_siz, max_result

    def create_new_network(self, id_layer=None):

        # generate input neuron
        self.load_input_neuron(id_layer)

        # generate hidden neuron layer, not output neuron layer
        self.load_hidden_neuron(True, id_layer)

        # generate output neuron layer
        self.load_output_neuron(True, id_layer)

    def load_network(self, id_layer=None):
        self.load_input_neuron(id_layer)
        self.load_hidden_neuron(False, id_layer)
        self.load_output_neuron(False, id_layer)

    def load_input_neuron(self, id_layer=None):
        input_word_key = neural_mod.NeuralInputKeyWord.query.filter_by(id_layer=id_layer).all()
        dict_neuron_in_lair = {}
        self.count_word_key = 0
        for word_key in input_word_key:
            dict_neuron_in_lair[word_key.id] = NeuralInput(word_key.id,
                                                           word_key.this_neural_lair,
                                                           word_key.neural_key_word,
                                                           0,
                                                           False if word_key.neural_key_word != 'zero' else True)
            self.count_word_key += 1
        self.dict_neural_layer[0] = dict_neuron_in_lair

    def load_hidden_neuron(self, generate_weight=True, id_layer=None):
        settings = neural_mod.NeuralSettings.query.filter_by(key='len_hidden_layer').first()
        self.len_hidden_layer = int(settings.settings) + 1
        for num_layer in range(1, self.len_hidden_layer, 1):
            if generate_weight:
                settings = neural_mod.NeuralSettings.query.filter_by(key='neuron_layer_' + str(num_layer)).first()
                count_hidden_neuron_in_layer = settings.settings
                for i in range(1, int(count_hidden_neuron_in_layer)+1, 1):
                    neuron = neural_mod.NeuralHiddenLair(this_neuron_lair=num_layer,
                                                         input_neuron_lair=num_layer - 1,
                                                         id_siz=None,
                                                         id_layer=id_layer)
                    db.session.add(neuron)
                db.session.commit()
            select = neural_mod.NeuralHiddenLair.query.\
                filter(and_(neural_mod.NeuralHiddenLair.this_neuron_lair == num_layer,
                            neural_mod.NeuralHiddenLair.id_layer == id_layer)).all()

            dict_neuron_in_lair = {}
            for item in select:
                dict_weight = {}
                hidden_neuron = NeuralHidden(id_neuron=item.id,
                                             this_layer=num_layer,
                                             input_neuron_lair=num_layer - 1,
                                             id_siz=None,
                                             dict_weight=dict_weight,
                                             out_result=0)
                dict_neuron_in_lair[item.id] = self.generate_weights(generate_weight,
                                                                     hidden_neuron)
            self.dict_neural_layer[num_layer] = dict_neuron_in_lair
            print(num_layer, 'generate hidden')

    def load_output_neuron(self, generate_weight, id_layer):
        if generate_weight:
            select = siz_mod.AllSiz.query.\
                join(neural_mod.NeuralLearn, neural_mod.NeuralLearn.id_out_name_siz == siz_mod.AllSiz.id).\
                filter(neural_mod.NeuralLearn.id_layer == id_layer).all()
            for output_neuron in select:
                neuron = neural_mod.NeuralHiddenLair(this_neuron_lair=self.len_hidden_layer,
                                                     input_neuron_lair=self.len_hidden_layer - 1,
                                                     id_siz=output_neuron.id,
                                                     id_layer=id_layer)
                db.session.add(neuron)
            db.session.commit()

        select = neural_mod.NeuralHiddenLair.query.\
            filter(and_(neural_mod.NeuralHiddenLair.this_neuron_lair == self.len_hidden_layer,
                        neural_mod.NeuralHiddenLair.id_layer == id_layer)).all()

        dict_neuron_in_lair = {}
        for item in select:
            dict_weight = {}
            hidden_neural = NeuralHidden(id_neuron=item.id,
                                         this_layer=self.len_hidden_layer,
                                         input_neuron_lair=self.len_hidden_layer - 1,
                                         id_siz=item.id_siz,
                                         dict_weight=dict_weight,
                                         out_result=0)

            dict_neuron_in_lair[item.id] = self.generate_weights(generate_weight,
                                                                 hidden_neural)
        self.dict_neural_layer[self.len_hidden_layer] = dict_neuron_in_lair

    def generate_weights(self, generate_weight, neuron):
        dict_weight = {}
        if generate_weight:
            neuron.generate_weight(self.dict_neural_layer)
        else:
            select = neural_mod.NeuronWeight.query.filter_by(id_neuron=neuron.id_neuron).all()
            for weight in select:
                dict_weight[weight.id_input_neuron] = weight.weight_neuron
            neuron.dict_weight = dict_weight
        return neuron

    def save_network(self):
        global progress_neural
        for num_layer in range(1, self.len_hidden_layer+1, 1):
            for key, select_neuron in self.dict_neural_layer[num_layer].items():
                for id_input, weight in select_neuron.dict_weight.items():
                    weight_in_base = neural_mod.NeuronWeight(id_neuron=select_neuron.id_neuron,
                                                             id_input_neuron=id_input,
                                                             weight_neuron=weight)

                    db.session.add(weight_in_base)
        db.session.commit()
        progress_neural = 100


def clear_table_neural():
    app.app_context().push()
    db.session.close()
    try:
        neural_mod.NeuronWeight.__table__.drop(engine, checkfirst=False)
        neural_mod.NeuralHiddenLair.__table__.drop(engine, checkfirst=False)
    except:
        print('clear_table_neural: error')
    db.create_all()


class NeuralInput:
    def __init__(self, id_neuron, this_layer, neural_key, out_result, zero):
        self.id_neuron = id_neuron
        self.this_layer = this_layer
        self.neural_key = neural_key
        self.out_result = out_result
        self.zero = zero

    def search_key(self, input_string):
        if self.neural_key.lower() in input_string.lower():
            self.out_result = 1
        else:
            self.out_result = 0
        if self.zero:
            self.out_result = 1


# усть словарь dict_neural_lair слоев в котором по ключам(номер слоя) лежат словари нейронов данного слоя
# dict_neuron_in_lair в котором по ключам( id из базы данных ) содержит экземпляр класса нейрона
class NeuralHidden:
    def __init__(self, id_neuron=None,
                 this_layer=None,
                 input_neuron_lair=0,
                 id_siz=None,
                 dict_weight=None,
                 out_result=0,
                 list_no_del=None):

        if dict_weight is None:
            dict_weight = {}
        if list_no_del is None:
            list_no_del = []

        self.id_neuron = id_neuron
        self.this_layer = this_layer
        self.input_neuron_lair = input_neuron_lair
        self.id_siz = id_siz
        self.dict_weight = dict_weight
        self.out_result = out_result
        self.list_no_del = list_no_del

    def generate_weight(self, dict_neural_lair):
        dict_neuron_in_lair_input = dict_neural_lair[self.input_neuron_lair]
        self.dict_weight.clear()
        for id_prev_neuron, val in dict_neuron_in_lair_input.items():
            self.dict_weight[id_prev_neuron] = random.uniform(0, 0.3)

    def calculate_activation(self, dict_neural_lair):
        dict_neuron_input_lair = dict_neural_lair[self.input_neuron_lair]
        sum_weight = 0
        for key, val in self.dict_weight.items():
            sum_weight += dict_neuron_input_lair[key].out_result * val
        self.out_result = self.calculate_sigmoid(sum_weight)

    def learning(self, dict_neural_lair, error_in, learning_speed):
        weight_delta = error_in * self.out_result * (1 - self.out_result)
        dict_neuron_previous_lair = dict_neural_lair[self.input_neuron_lair]
        for key, val in self.dict_weight.items():
            prev_output = dict_neuron_previous_lair[key].out_result
            self.dict_weight[key] = val - prev_output * weight_delta * learning_speed
            # корректируем веса предыдущего слоя, если предыдущий слой не является входным
            num_input = self.input_neuron_lair-1
            while num_input > 0:
                previous_neuron_lair = dict_neural_lair[num_input]
                for key_s, prev_neuron in previous_neuron_lair.items():
                    prev_neuron.learning(dict_neural_lair,
                                         self.dict_weight[key] * weight_delta,
                                         learning_speed)
                num_input -= 1

    def calculate_sigmoid(self, item):
        if (1 + math.exp(-item)) != 0:
            return 1 / (1 + math.exp(-item))
        else:
            return 1 / 0.000001
