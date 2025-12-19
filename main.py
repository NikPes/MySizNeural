from app import app
import os
import warnings

# Фильтрация логов
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings("ignore", message="pkg_resources is deprecated")
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'

if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)
