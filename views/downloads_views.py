from flask import render_template, request, Blueprint, jsonify, send_file, send_from_directory
from flask_login import login_required, current_user
from sqlalchemy import MetaData

from procedure.menu_nav import build_menu
import os

from app import db
from config import basedir, engine
import logic_models.downloads_logic as down_log
import models.downloads_models as down_mod


blu_downloads = Blueprint('link_downloads',
                          __name__,
                          template_folder='/templates',
                          static_folder='/static')


# --------------------------------------------------------------------------------------
@blu_downloads.route('/', methods=['GET', 'POST'])
@login_required
def downloads_show():
    menu = build_menu(current_user)
    return render_template('link_downloads.html', menu=menu)


# --------------------------------------------------------------------------------------
@blu_downloads.route('/delete', methods=['POST'])
@login_required
def info_delete_record():
    get_dat = request.get_json()
    data = []
    if get_dat['nameTableInBase'] == 'LinkDownloads':
        link = down_mod.LinkDownloads.query.filter_by(id=int(get_dat['idDelete'])).first()
        name_of_delete = link.name_file
        return jsonify({'title': 'Вы действительно хотите удалить файл?',
                        'name_of_delete': name_of_delete,
                        'data': data,
                        'infoDelete': False})

    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_downloads.route('/delete_record', methods=['POST'])
@login_required
def delete_record():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'LinkDownloads':
        select = down_mod.LinkDownloads.query.filter_by(id=int(get_dat['idDelete'])).first()
        try:
            os.remove(basedir + '/download/' + select.name_file)
        except:
            pass
        down_mod.LinkDownloads.query.filter_by(id=int(get_dat['idDelete'])).delete(synchronize_session='evaluate')
        db.session.commit()
        return jsonify({'action': 'success'})

    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_downloads.route('/getNameHead', methods=['POST'])
@login_required
def get_head_name():
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'LinkDownloads':
        list_tab_name, order = down_log.ActionLinkDownloads.get_head_name()
        return jsonify({'list_tab_name': list_tab_name, 'order': order})
    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_downloads.route('/changeData', methods=['POST'])
@login_required
def get_data_list():
    get_dat = request.get_json()
    in_page = int(get_dat['in_page'])
    page = int(get_dat['page'])
    if get_dat['nameTableInBase'] == 'LinkDownloads':
        down_mod.LinkDownloads.page = page
        down_mod.LinkDownloads.in_page = in_page
        data, order, count = down_log.ActionLinkDownloads.get_data_list()
        return jsonify({'data': data, 'order': order, 'count': count})

    return jsonify({'error': 'Что то пошло не так :('})


# --------------------------------------------------------------------------------------
@blu_downloads.route('/link_downloads/', methods=['GET', 'POST'])
@login_required
def link_downloads():
    metadata = MetaData()
    metadata.reflect(bind=engine)
    get_dat = request.get_json()
    if get_dat['nameTableInBase'] == 'LinkDownloads':
        id_file = int(get_dat['id_file'])
        filename = down_mod.LinkDownloads.query.filter_by(id=id_file).first()
        return send_from_directory(directory=basedir + '/download/',
                                   path=filename.name_file,
                                   download_name=filename.name_file,
                                   as_attachment=True)
    return jsonify({'error': 'Что то пошло не так :('})

