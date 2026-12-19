import json
import os
import secrets
from pathlib import Path

from flask import Flask, render_template, session

from access import login_required
from auth.route import blueprint_auth
from lab4.query_bp.route import blueprint_query
from lab4.report_bp.route import blueprint_report
from lab4.visit_bp.route import blueprint_visit


app = Flask(__name__)
app.secret_key = os.getenv('LAB4_SECRET_KEY') or secrets.token_hex(32)
app.config['db_config'] = {'dsn': os.environ['DATABASE_URL'], 'connect_timeout': 4}
app.config['AUTH_URL'] = os.getenv('AUTH_URL', 'http://127.0.0.1:5004/find-user')
app.config['REDIS_HOST'] = os.getenv('REDIS_HOST', '127.0.0.1')
with open(Path(__file__).with_name('access.json'), encoding='utf-8') as f:
    app.config['group_permissions'] = json.load(f)
app.register_blueprint(blueprint_auth, url_prefix='/auth')
app.register_blueprint(blueprint_query, url_prefix='/query')
app.register_blueprint(blueprint_visit, url_prefix='/visit')
app.register_blueprint(blueprint_report, url_prefix='/report')

@app.get('/')
@login_required
def main_menu():
    return render_template('lab4_menu.html', user_group=session['user_group'])

@app.get('/exit')
def exit_func():
    session.clear()
    return 'До свидания'


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003)
