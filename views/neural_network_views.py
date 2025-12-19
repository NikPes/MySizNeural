from flask import render_template, request, Blueprint, jsonify, redirect, url_for
from flask_login import login_required, current_user
from procedure.menu_nav import build_menu
from datetime import datetime
from threading import Thread
import json

from app import db, logger
from config import basedir
import models.neural_models as neural_mod
import models.group_siz_models as siz_mod
import logic_models.neural_logic as neural_log
import logic_models.working_logic as work_log
import models.working_stack_models as stack_mod
import procedure.imp_excel as imp_excel
import procedure.exp_excel as exp_excel
from config import engine

myThreadNeural = 0

blu_neural_network = Blueprint('neural',
                               __name__,
                               template_folder='../templates',
                               static_folder='../static')


def clear_neural_key():
    db.session.close()
    try:
        neural_mod.NeuralInputKeyWord.__table__.drop(engine, checkfirst=False)
        db.create_all()
    except:
        logger.error('clear_neural_key error: ', current_user)


def clear_neural_hidden():
    db.session.close()
    try:
        neural_mod.NeuralHiddenLair.__table__.drop(engine, checkfirst=False)
        neural_mod.NeuronWeight.__table__.drop(engine, checkfirst=False)
        db.create_all()
    except:
        logger.error('clear_neural_hidden error: ', current_user)


def clear_neural_learning():
    db.session.close()
    try:
        neural_mod.NeuralLearn.__table__.drop(engine, checkfirst=False)
        db.create_all()
    except:
        logger.error('clear_neural_learning error: ', current_user)


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/', methods=['GET', 'POST'])
@login_required
def neural_show():
    if current_user.status_user == 'root':
        menu = build_menu(current_user)
        return render_template('neural.html', menu=menu)
    return redirect(url_for('login.login'))


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'NeuralLayer':
        order, list_tab_name = neural_log.ActionNeuralLayer.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    if get_dat['nameTableInBase'] == 'NeuralLearn':
        order, list_tab_name = neural_log.ActionNeuralLearn.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'NeuralLayer':
        neural_mod.NeuralLayer.page = page
        neural_mod.NeuralLayer.in_page = in_page
        order, data, count = neural_log.ActionNeuralLayer.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    if get_dat['nameTableInBase'] == 'NeuralLearn':
        neural_mod.NeuralLearn.page = page
        neural_mod.NeuralLearn.in_page = in_page
        order, data, count = neural_log.ActionNeuralLearn.get_data_list(id_master=int(get_dat['idMaster']))
        return jsonify({'data': data, 'order': order, 'count': count, 'show': 'true'})

    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/infoAdd', methods=['POST'])
@login_required
def get_info_to_add():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'NeuralLayer':
        order, data, list_tab_name, type_field, drop_field, def_drop = neural_log.ActionNeuralLayer.get_to_add()
        return jsonify({'title': 'Добавляем группу Neural Network', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})

    if get_dat['nameTableInBase'] == 'NeuralLearn':
        if get_dat['idMaster']:
            if neural_mod.NeuralLayer.query.filter_by(id=int(get_dat['idMaster'])).first():
                master = neural_mod.NeuralLayer.query.filter_by(id=int(get_dat['idMaster'])).first()
            else:
                master = None
            order, data, list_tab_name, type_field, drop_field, def_drop = \
                neural_log.ActionNeuralLearn.get_to_add()
            return jsonify({'title': 'Добавляем соответствие СИЗ для обучения', 'data': data, 'order': order,
                            'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                            'defDrop': def_drop, 'master': 'в группу Neural Network: ' + master.name_layer})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/newRecords', methods=['POST'])
@login_required
def new_records():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'NeuralLayer':
        data = get_dat['dataInput']
        name_layer = data['name_layer'].strip()
        name_layer = neural_mod.NeuralLayer(name_layer=name_layer)
        valid = neural_log.ActionNeuralLayer.add_record(name_layer)
        return jsonify({'valid': valid})

    if get_dat['nameTableInBase'] == 'NeuralLearn':
        data = get_dat['dataInput']
        input_name_siz = data['input_name_siz'].strip()
        id_out_name_siz = data['id_out_name_siz']
        learn = neural_mod.NeuralLearn(input_name_siz=input_name_siz,
                                       id_out_name_siz=int(id_out_name_siz),
                                       id_layer=int(get_dat['idMaster']))
        valid = neural_log.ActionNeuralLearn.add_learn(learn)
        return jsonify({'valid': valid})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/getToEdit', methods=['POST'])
@login_required
def get_to_edit():
    get_dat = request.get_json()
    id_edit = get_dat['idEdit']
    if get_dat['nameTableInBase'] == 'NeuralLearn':
        order, data, list_tab_name, type_field, drop_field, def_drop = neural_log.ActionNeuralLearn.get_to_edit(
            id_edit=id_edit)
        return jsonify({'title': 'Редактируем соответствие для обучения сети', 'data': data, 'order': order,
                        'list_tab_name': list_tab_name, 'type_field': type_field, 'drops': drop_field,
                        'defDrop': def_drop, 'master': ''})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/edit', methods=['POST'])
@login_required
def edit_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'NeuralLearn':
        data = get_dat['dataInput']
        neural_learn = neural_mod.NeuralLearn.query.get(data['idEdit'])
        neural_learn.input_name_siz = data['input_name_siz'].strip()
        neural_learn.id_out_name_siz = data['id_out_name_siz']
        valid = neural_log.ActionNeuralLearn.edit_neural_learn(neural_learn)
        return jsonify({'valid': valid})

    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/working_of_neural', methods=['POST'])
@login_required
def working_of_neural():
    global myThreadNeural
    get_dat = request.get_json()
    if get_dat['action'] == 'training':
        status_neural = stack_mod.WorkingStack.query.filter_by(work_process_key='neural_in_learn').first()
        status_neural.work_process_status = 'True'
        db.session.commit()
        status_neural = stack_mod.WorkingStack.query.filter_by(work_process_key='neural_in_use').first()
        if status_neural.work_process_status == 'True':
            return jsonify({'action': 'deferred learning'})
        else:
            myThreadNeural = Thread(target=neural_log.action_training_neural)
            myThreadNeural.start()
            return jsonify({'action': 'stop'})

    if get_dat['action'] == 'recognize':
        myThreadNeural = Thread(target=neural_log.action_recognize_siz())
        myThreadNeural.start()
        return jsonify({'action': 'stop'})
    return jsonify({'action': 'stop'})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/clear_neural', methods=['POST'])
@login_required
def clear_neural():
    get_dat = request.get_json()
    if get_dat['action'] == 'clear_neural_key':
        clear_neural_key()
        return jsonify({'action': 'true'})
    if get_dat['action'] == 'clear_neural_learning':
        clear_neural_learning()
        return jsonify({'action': 'true'})

    return jsonify({'action': 'error'})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/import_learn_neural', methods=['POST'])
@login_required
def import_learn_neural():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    column_learn_input_name = get_dat['column_learn_input_name']
    column_learn_out_name = get_dat['column_learn_out_name']
    column_learn_OTT = get_dat['column_learn_OTT']
    act = get_dat['act']
    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir + '/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.learn_neural, args=(place_file,
                                                               column_learn_input_name,
                                                               column_learn_out_name,
                                                               column_learn_OTT,
                                                               act))
        myThread.start()
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/input_key_word', methods=['POST'])
@login_required
def input_key_word():
    file = request.files.get('file')
    get_dat = json.loads(request.form.get('column'))
    column_key_word = get_dat['column_key_word']
    act = get_dat['act']

    if file:
        time = datetime.strftime(datetime.now(), "%H-%M-%S")
        place_file = basedir + '/upload/temp(' + time + ').xlsx'
        file.save(place_file)
        global myThread
        myThread = Thread(target=imp_excel.key_word, args=(place_file, column_key_word, act))
        myThread.start()
    return jsonify({'action': 'success'})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'NeuralLayer':
        select = neural_mod.NeuralLayer.query.get(get_dat['idDelete'])
        name_of_delete = select.name_layer

        return jsonify({'title': 'Вы действительно хотите удалить группу СИЗ Neural Network?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    if get_dat['nameTableInBase'] == 'NeuralLearn':
        neural_learn_select = neural_mod.NeuralLearn.query.get(get_dat['idDelete'])
        if siz_mod.AllSiz.query.filter_by(id=neural_learn_select.id_out_name_siz).first():
            all_siz = siz_mod.AllSiz.query.filter_by(id=neural_learn_select.id_out_name_siz).first()
        else:
            all_siz = siz_mod.AllSiz.query.first()
        name_of_delete = neural_learn_select.input_name_siz + ' <span style="color: #D60800; fontWeight: bold"> = </span> (' + \
                         work_log.ActionSTDGender.get_gender(id_item=all_siz.id_gender_siz) + ') ' + \
                         all_siz.siz_name + ' (ОТТ: "' + all_siz.ott + '")'

        return jsonify({'title': 'Вы действительно хотите удалить соответствие?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'NeuralLayer':
        clear_neural_hidden()
        neural_mod.NeuralLayer.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    if get_dat['nameTableInBase'] == 'NeuralLearn':
        neural_mod.NeuralLearn.query.filter_by(id=int(get_dat['idDelete'])).delete(
            synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/export_excel', methods=['GET', 'POST'])
@login_required
def export_excel():
    get_dat = request.get_json()
    if get_dat['exp_info'] == 'exportKeyNeural':
        exp_excel.export_key_neural(current_user)
    return jsonify({'action': 'success'})


# --------------------------------------------------------------------------------------
@blu_neural_network.route('/progress', methods=['POST'])
def progress():
    global myThreadNeural
    if myThreadNeural:
        progress_show = 0
        get_dat = request.get_json()
        if get_dat['message'] == 'get_progress_neural':
            progress_show = neural_log.progress_neural_logic
            if progress_show == 100:
                myThreadNeural.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})

        if get_dat['message'] == 'get_progress_neural_logic':
            progress_show = neural_log.progress_neural_logic
            if progress_show == 100:
                myThreadNeural.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})

        if get_dat['message'] == 'get_progress_excel_exp':
            progress_show = exp_excel.progress_excel
            if progress_show == 100:
                myThreadNeural.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})

        if get_dat['message'] == 'get_progress_excel_imp':
            progress_show = imp_excel.progress_bar
            if progress_show == 100:
                myThreadNeural.join()
                return jsonify({'progress': int(progress_show), 'action': 'stop'})
            return jsonify({'progress': int(progress_show), 'action': ''})
        if progress_show == 100:
            myThreadNeural.join()
            return jsonify({'progress': progress_show, 'action': 'stop'})

        return jsonify({'progress': int(progress_show), 'action': ''})

    return jsonify({'action': 'stop'})
