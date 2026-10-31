import json
from pathlib import Path

from flask import Flask, render_template, session

from auth.route import blueprint_auth
from access import login_required
from lab2.query_bp.route import blueprint_query

app = Flask(__name__)
app.secret_key = 'polyclinic-lab2-secret'

app.register_blueprint(blueprint_auth, url_prefix='/auth')
app.register_blueprint(blueprint_query, url_prefix='/query')

config_path = (Path(__file__).resolve().parent.parent / 'data' / 'db_config_lab2.json')

with open(config_path, encoding='utf-8') as config_file:
    app.config['db_config'] = json.load(config_file)

with open(config_path.parent / 'access.json', encoding='utf-8') as access_file:
    app.config['group_permissions'] = json.load(access_file)


@app.route('/')
@login_required
def main_menu():
    return render_template('internal_user_menu.html', user_group=session['user_group'])

@app.route('/exit')
def exit_func():
    session.clear()
    return 'До свидания'

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001, debug=True)
