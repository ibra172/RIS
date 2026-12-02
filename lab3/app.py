import json
from pathlib import Path
from flask import Flask, render_template, session
from auth.route import blueprint_auth
from access import login_required
from lab3.query_bp.route import blueprint_query
from lab3.visit_bp.route import blueprint_visit

app = Flask(__name__)
app.secret_key = 'polyclinic-lab3-secret'
app.register_blueprint(blueprint_auth, url_prefix='/auth')
app.register_blueprint(blueprint_query, url_prefix='/query')
app.register_blueprint(blueprint_visit, url_prefix='/visit')
config_path = Path(__file__).resolve().parent
with open(config_path.parent/'data/db_config_lab2.json', encoding='utf-8') as f:
    app.config['db_config'] = json.load(f)
with open(config_path/'access.json', encoding='utf-8') as f:
    app.config['group_permissions'] = json.load(f)

@app.route('/')
@login_required
def main_menu():
    return render_template('internal_user_menu.html', user_group=session['user_group'])

@app.route('/exit')
def exit_func():
    session.clear()
    return 'До свидания'

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5002, debug=True)
