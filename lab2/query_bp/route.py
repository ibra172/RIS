from datetime import date
from os import path

from flask import Blueprint, render_template, request, session

from access import group_required
from database.sql_provider import SQLProvider
from lab2.query_bp.model_route import model_schedule, model_doctors_count


blueprint_query = Blueprint('query_bp', __name__, template_folder='templates')

provider = SQLProvider(path.join(path.dirname(__file__), 'sql'))


@blueprint_query.route('/schedule', methods=['GET', 'POST'])
@group_required
def schedule():
    if request.method == 'GET':
        return render_template('query/schedule.html')

    selected_date = request.form.get('selected_date', '')

    try:
        parsed_date = date.fromisoformat(selected_date)
    except ValueError:
        return render_template('query/schedule.html', error_message='Укажите корректную дату.')

    rows = model_schedule(parsed_date, provider)

    return render_template('query/schedule.html', rows=rows, selected_date=selected_date)


@blueprint_query.route('/doctors-count', methods=['GET'])
@group_required
def doctors_count():
    rows = model_doctors_count(provider)
    return render_template('query/doctors_count.html', rows=rows)

@blueprint_query.route('/', methods=['GET'])
@group_required
def query_menu():
    return render_template(
        'query/menu.html',
        user_group=session['user_group']
    )
