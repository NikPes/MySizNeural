from docx import Document
import os
from config import basedir
import re
from pymorphy2 import MorphAnalyzer
from nltk.corpus import stopwords
from stop_words import get_stop_words
import nltk
import pandas as pd
from gensim.models import Word2Vec

# nltk.download('stopwords')


patterns = "[A-Za-z0-9!#$%&'()*+,./:;<=>?@[\]^_`{|}~—\"\-]+"
stop_words = get_stop_words('russian')
morph = MorphAnalyzer()


w2v_model = Word2Vec(
    min_count=0,
    window=2,
    vector_size=300,
    negative=10,
    alpha=0.03,
    min_alpha=0.0007,
    sample=6e-5,
    sg=1)


def rescan_regulations():
    all_files = os.listdir(basedir + '/regulations')
    doc_files = filter(lambda x: x.endswith('.docx'), all_files)
    data = pd.Series([])
    for item_doc in doc_files:
        text_doc = scan_doc(item_doc)
        text_doc = text_doc.iloc[:, 0]
        data = data.append(text_doc, ignore_index=True)

    data = data.apply(lemmatization)
    data = data.dropna()
    w2v_model.build_vocab(data)
    w2v_model.train(data, total_examples=w2v_model.corpus_count, epochs=30, report_delay=1)
    w2v_model.init_sims(replace=True)


def repack_text(why_text=''):
    question = ''
    boo = False
    for word in why_text.split():
        if word in w2v_model.wv.vocab and isinstance(word, str):
            if boo:
                question += ' ' + word
            else:
                question += word
                boo = True
    print(question)
    question = lemmatization(question)
    print(question)
    if question != '' and question is not None:
        regulations = 'РД-13.110.00-КТН-031-18_с_Изм1'
        item_text = '12.5'
        second_text = w2v_model.wv.most_similar(positive=question)
    else:
        regulations = 'Не определено'
        item_text = 'Не определено'
        second_text = 'Искомые слова отсутствуют'
    return regulations, item_text, second_text


def scan_doc(doc_files):
    doc = Document(basedir + '/regulations/' + doc_files)
    text = pd.DataFrame({})
    # len(doc.paragraphs)
    for i in range(0, len(doc.paragraphs)):
        text.loc[i, 0] = doc.paragraphs[i].text
        
        # print(doc.paragraphs[i]._p.xml)
    return text


def lemmatization(doc):
    print(doc)
    doc = re.sub(patterns, ' ', doc)
    tokens = []
    for token in doc.split():
        if token and token not in stop_words and len(token) > 0:
            token = token.strip()
            # token = morph.normal_forms(token)[0]
            tokens.append(token)
    if len(tokens) > 0:
        return tokens
    return None
