from app import db, app
from flask_login import current_user

import numpy as np

from keras.models import Sequential, load_model
from keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.preprocessing.text import Tokenizer
from pymorphy2 import MorphAnalyzer
from stop_words import get_stop_words
import keras
import re
import pickle

import models.neural_models as neural_mod
import models.in_ikar_models as in_ikar_mod
import models.working_models as work_mod
import models.division_models as div_mod
from config import basedir

patterns = "[A-Za-z!#$%&'()*+,./:;<=>?@[\]^_`{|}~—\"]+"
stopwords_ru = get_stop_words("russian")
morph = MorphAnalyzer()
progress_neural_logic = 0


def progress(rows, index):
    global progress_neural_logic
    progress_neural_logic = round(100 / rows * index)


def neural_learn():
    max_tokens = 60

    app.app_context().push()
    select_learn = neural_mod.NeuralLearn.query.all()

    in_text, out_text, index_out = [], [], []
    for item in select_learn:
        in_text.append(item.input_name_siz)
        out_text.append(item.id_out_name_siz)
    # print(in_text)
    # print(len(in_text), 'input')
    # print(type(in_text), 'input')
    # print(out_text)
    # print(len(out_text), 'out')
    # print(type(out_text), 'out')

    tokenizer = Tokenizer()
    tokenizer.fit_on_texts(in_text)
    x_train = tokenizer.texts_to_sequences(in_text)

    x_train_pad = pad_sequences(x_train, maxlen=max_tokens, padding="post", truncating="post", value=0)
    x_train_pad = np.expand_dims(x_train_pad, 1)

    len_out_text = list(set(out_text))

    dict_out = dict(enumerate(len_out_text))
    out_text_pad = []
    for item in out_text:
        out_text_pad.append(list(dict_out.keys())[list(dict_out.values()).index(item)])

    x_train_pad = np.array(x_train_pad)
    out_text_pad = np.array(out_text_pad)
    embed_len = 8
    epoch_size = 25

    model = Sequential([
        keras.layers.Embedding(input_dim=len(tokenizer.word_index) + 100, output_dim=embed_len,
                               input_length=max_tokens),
        keras.layers.Flatten(),
        keras.layers.Dense(6000, activation='tanh'),
        keras.layers.Dense(1024, activation='tanh'),
        keras.layers.Dense(len(len_out_text), activation="softmax")
    ])
    # model = Sequential([
    #     keras.layers.Embedding(input_dim=len(tokenizer.word_index) + 100, output_dim=embed_len,
    #                            input_length=max_tokens),
    #     keras.layers.Flatten(),
    #     keras.layers.Dense(3028, activation='tanh'),
    #     keras.layers.Dense(1024, activation='tanh'),
    #     keras.layers.Dense(len(len_out_text), activation="softmax")
    # ])
    model.summary()
    # loss_manual = keras.losses.CategoricalCrossentropy()

    opt = keras.optimizers.Adam(learning_rate=0.001)
    loss = "sparse_categorical_crossentropy"
    # loss = "categorical_crossentropy"
    model.compile(optimizer=opt, loss=loss, metrics=["accuracy"])
    x_train_pad = np.reshape(x_train_pad, (x_train_pad.shape[0], x_train_pad.shape[2]))

    model.fit(x_train_pad, out_text_pad, batch_size=12, epochs=epoch_size)

    # saving ii
    with open(basedir+'/ii/'+'tokenizer.pickle', 'wb') as handle:
        pickle.dump(tokenizer, handle, protocol=pickle.HIGHEST_PROTOCOL)
    model.save(basedir+'/ii/'+'my_model.keras')  # creates a HDF5 file 'my_model.h5'
    with open(basedir+'/ii/'+'saved_dictionary.pkl', 'wb') as f:
        pickle.dump(dict_out, f)


def predict_siz():
    # loading ii
    with open(basedir+'/ii/'+'tokenizer.pickle', 'rb') as handle:
        tokenizer = pickle.load(handle)
    model = load_model(basedir+'/ii/'+'my_model.keras')
    with open(basedir+'/ii/'+'saved_dictionary.pkl', 'rb') as f:
        dict_out = pickle.load(f)

    access = current_user.access_user
    select_siz = in_ikar_mod.InIkar.query.\
        join(div_mod.Division, div_mod.Division.access_status == access).\
        join(work_mod.Working, work_mod.Working.id_division == div_mod.Division.id).\
        filter(in_ikar_mod.InIkar.personnel_number == work_mod.Working.personnel_number).\
        all()

    count = in_ikar_mod.InIkar.query.\
        join(div_mod.Division, div_mod.Division.access_status == access).\
        join(work_mod.Working, work_mod.Working.id_division == div_mod.Division.id).\
        filter(in_ikar_mod.InIkar.personnel_number == work_mod.Working.personnel_number).\
        count()
    max_tokens = 60
    i = 0
    for item in select_siz:
        in_text = [item.siz_name_ikar]
        predict_text = tokenizer.texts_to_sequences(in_text)
        predict_text = pad_sequences(predict_text, maxlen=max_tokens, padding="post", truncating="post", value=0)
        predict_text = np.array(predict_text)
        result_predict = model.predict(predict_text, verbose=0)
        predict_all_siz = dict_out.get(result_predict.argmax())
        item.id_all_siz = predict_all_siz
        item.result_neural = round(float(result_predict.max()), 3)
        db.session.add(item)
        i += 1
        progress(count, i)
    db.session.commit()
    print('complete')
    global progress_bar
    progress_bar = 100
    return False


def tokenizer_text(doc):
    doc = re.sub(patterns, ' ', doc)
    tokens = []
    for token in doc.split():
        if token and token not in stopwords_ru:
            token = token.strip()
            token = morph.normal_forms(token)[0]

            tokens.append(token)
    if len(tokens) > 0:
        return tokens
    return None
