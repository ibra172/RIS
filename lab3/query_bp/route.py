from os import path
from flask import Blueprint, render_template, request, session
from access import group_required
from database.sql_provider import SQLProvider
from lab3.query_bp.model_route import model_schedule, model_doctors_count

blueprint_query = Blueprint('query_bp', __name__, template_folder='templates')
provider = SQLProvider(path.join(path.dirname(__file__), 'sql'))

@blueprint_query.route('/')
@group_required
def query_menu():
    return render_template('query/menu.html', user_group=session['user_group'])

@blueprint_query.route('/schedule', methods=['GET', 'POST'])
@group_required
def schedule():
    if request.method == 'GET':
        return render_template('query/schedule.html')
    res_info = model_schedule(request.form, provider)
    return render_template('query/schedule.html', rows=res_info.result,
                           selected_date=request.form.get('selected_date',''),
                           error_message=res_info.error_message)

@blueprint_query.route('/doctors-count')
@group_required
def doctors_count():
    res_info = model_doctors_count(provider)
    return render_template('query/doctors_count.html', rows=res_info.result,
                           error_message=res_info.error_message)
