import os
from sqlalchemy import create_engine

import yaml

basedir = os.path.abspath(os.path.dirname(__file__))

bad_symbol = ['\\', ':', '*', '?', '"', '<', '>', '|', '+', '%', '!', '@']

cfg = yaml.load(open(basedir + '/cfg.yaml'), Loader=yaml.FullLoader)

configs = {
    'user': cfg['user'],
    'password': cfg['password'],
    'host': cfg['host'],
    'database': cfg['db']
}
# pymysql mysqlconnector
engine = create_engine('postgresql://' +
                       configs['user'] + ':' +
                       configs['password'] + '@' +
                       configs['host'] + '/' +
                       configs['database'])


class Config(object):
    SECRET_KEY = 'ThisMainFirstFlaskprogramm'
    SQLALCHEMY_DATABASE_URI = 'postgresql://' + \
                              configs['user'] + ':' + \
                              configs['password'] + '@' + \
                              configs['host'] + '/' + \
                              configs['database']
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_MIGRATE_REPO = os.path.join(basedir, 'db_repos')
    CREATE_TABLE = True
