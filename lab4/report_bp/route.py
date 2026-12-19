from datetime import date
import json
from pathlib import Path
import secrets

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from psycopg2 import Error

from access import group_required
from database.sql_provider import SQLProvider
from lab4.report_bp.model_route import create_report, view_report

BASE = Path(__file__).resolve().parent
blueprint_report = Blueprint('report_bp', __name__, template_folder='templates')
provider = SQLProvider(BASE / 'sql')
reports = json.loads((BASE / 'reports.json').read_text(encoding='utf-8'))


@blueprint_report.get('/')
@group_required
def menu():
    return render_template('reports/menu.html', reports=reports)


@blueprint_report.route('/<report_id>', methods=['GET', 'POST'])
@group_required
def report(report_id):
    definition = reports.get(report_id)
    if definition is None:
        abort(404)
    today = date.today()
    month = request.values.get('month', str(today.month))
    year = request.values.get('year', str(today.year))
    rows = None
    error = None
    source = None
    if 'report_form_token' not in session:
        session['report_form_token'] = secrets.token_urlsafe(32)
    if request.method == 'POST':
        token = request.form.get('token', '').encode('utf-8')
        if not secrets.compare_digest(session['report_form_token'].encode('utf-8'), token):
            abort(400)
    if request.method == 'POST' or 'month' in request.args or 'year' in request.args:
        try:
            parsed_month, parsed_year = int(month), int(year)
            if not (1 <= parsed_month <= 12 and 1 <= parsed_year <= 9998):
                raise ValueError()
        except ValueError:
            error = 'Введите месяц от 1 до 12 и год от 1 до 9998.'
        else:
            if request.method == 'POST':
                error = create_report(definition, provider, parsed_month, parsed_year)
                if error is None:
                    flash('Отчёт сформирован.')
                    return redirect(url_for('report_bp.report', report_id=report_id,
                                            month=parsed_month, year=parsed_year))
            else:
                try:
                    rows, source = view_report(report_id, definition, provider, parsed_month, parsed_year)
                    if not rows:
                        error = 'Отчёт за этот период ещё не создан.'
                except Error:
                    error = 'Не удалось прочитать отчёт. Проверьте подключение к базе.'
    return render_template('reports/report.html', definition=definition, report_id=report_id,
                           month=month, year=year, rows=rows, error=error, source=source)
