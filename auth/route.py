from os import path

from flask import (
    Blueprint, render_template, request,
    session, redirect, url_for
)

from database.sql_provider import SQLProvider
from auth.model_route import model_auth


blueprint_auth = Blueprint(
    'auth_bp',
    __name__,
    template_folder='templates'
)

provider = SQLProvider(
    path.join(path.dirname(__file__), 'sql')
)


@blueprint_auth.route('/', methods=['GET', 'POST'])
def auth_index():
    if request.method == 'GET':
        return render_template('login.html')

    user = model_auth(request.form, provider)

    if user is None:
        return render_template(
            'login.html',
            error_message='Неверный логин или пароль либо поля не заполнены.'
        )

    session.clear()
    session['user_id'] = user[0]
    session['user_group'] = user[1]

    return redirect(url_for('main_menu'))
