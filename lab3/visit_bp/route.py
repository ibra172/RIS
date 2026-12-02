from datetime import date
from os import path
from flask import Blueprint, render_template, request, redirect, url_for, session
from access import group_required
from database.sql_provider import SQLProvider
from lab3.visit_bp.model_route import model_visit_list, model_visit_confirm, model_visit_save, model_visit_cancel

blueprint_visit = Blueprint('visit_bp', __name__, template_folder='templates')
provider = SQLProvider(path.join(path.dirname(__file__), 'sql'))

@blueprint_visit.route('/')
@group_required
def visit_list():
    res_info = model_visit_list(request.args, provider)
    return render_template('visit/list.html', rows=res_info.result,
        selected_date=request.args.get('selected_date', date.today().isoformat()),
        error_message=res_info.error_message,
        record_id=session.pop('last_record_id', None),
        message=session.pop('visit_message', ''))

@blueprint_visit.route('/<int:schedule_id>')
@group_required
def visit_confirm(schedule_id):
    res_info = model_visit_confirm(schedule_id, provider)
    return render_template('visit/confirm.html', visit=res_info.result,
                           error_message=res_info.error_message)

@blueprint_visit.route('/<int:schedule_id>/save', methods=['POST'])
@group_required
def visit_save(schedule_id):
    res_info = model_visit_save(schedule_id, provider)
    if res_info.status:
        session['last_record_id'] = res_info.result['record_id']
        return redirect(url_for('visit_bp.visit_list', selected_date=res_info.result['selected_date']))
    return render_template('visit/error.html', error_message=res_info.error_message)


@blueprint_visit.route('/<int:schedule_id>/cancel', methods=['GET', 'POST'])
@group_required
def visit_cancel(schedule_id):
    if request.method == 'GET':
        res_info = model_visit_confirm(schedule_id, provider)
        return render_template('visit/cancel.html', visit=res_info.result,
                               error_message=res_info.error_message)
    res_info = model_visit_cancel(schedule_id, provider)
    if res_info.status:
        session.pop('last_record_id', None)
        session['visit_message'] = 'Отметка явки отменена. Пустая запись о посещении удалена.'
        return redirect(url_for('visit_bp.visit_list', selected_date=res_info.result['selected_date']))
    return render_template('visit/error.html', error_message=res_info.error_message)
