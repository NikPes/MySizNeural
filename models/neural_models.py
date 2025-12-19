from app import db

# key = 'len_hidden_layer' values = '2' количество скрытых слоев нейронной сети выходной слой добавляется автоматом
# key = 'neuron_layer_' + '1' values = '50' количество нейронов в первом слое
# key = 'neuron_layer_' + '2' values = '50' количество нейронов во втором слое
# key = 'learn_cycles' values = '500' количество циклов обучения
# key = 'learning_speed' values = '0.04' скорость обучения сети
# key = 'prev_count_word_key' values = '100' количество входных нейронов согласно ключевым словам
# key = 'neural_network_is_learn' = True/False обучена ли сеть


class NeuralLayer(db.Model):
    __tablename__ = "NeuralLayer"
    id = db.Column(db.Integer, primary_key=True)
    name_layer = db.Column(db.String(32), unique=True, nullable=True)

    order = ['id', 'name_layer']

    in_page = 20
    page = 0

    def __init__(self, name_layer=None):
        self.name_layer = name_layer

    def __repr__(self):
        return "<NeuralLayer(name_layer='%s')" % self.name_layer


class NeuralLearn(db.Model):
    __tablename__ = "NeuralLearn"
    id = db.Column(db.Integer, primary_key=True)
    input_name_siz = db.Column(db.String(512), unique=False, nullable=False)
    id_out_name_siz = db.Column(db.Integer, db.ForeignKey('AllSiz.id', ondelete='CASCADE'))
    id_layer = db.Column(db.Integer, db.ForeignKey('NeuralLayer.id', ondelete='CASCADE'))

    order = ['id', 'input_name_siz', 'id_out_name_siz']

    in_page = 25
    page = 0

    def __init__(self, input_name_siz="not fill", id_out_name_siz=None, id_layer=None):
        self.input_name_siz = input_name_siz
        self.id_out_name_siz = id_out_name_siz
        self.id_layer = id_layer

    def __repr__(self):
        return "<NeuralLearn(input_name_siz='%s', id_out_name_siz='%s')>" % (self.input_name_siz,
                                                                             self.id_out_name_siz)

