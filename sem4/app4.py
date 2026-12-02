import json
from flask import Flask, render_template, session
from auth.route import blueprint_auth
from query_bp.route import blueprint_query
from access import login_required

app = Flask(__name__)
app.secret_key = 'You will never quess'

app.register_blueprint(blueprint_auth, url_prefix="/auth")
app.register_blueprint(blueprint_query, url_prefix="/query")

with open('../data/db_config_lab1.json') as f:
    app.config['db_config'] = json.load(f)

@app.route('/')
@login_required
def main_menu():
    user_group = session['user_group']
    return render_template("internal_user_menu.html", user_group=user_group)

@app.route('/exit')
def exit_func():
    session.clear()
    return 'До свидания'

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001, debug=True)
