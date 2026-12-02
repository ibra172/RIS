from datetime import date
import psycopg2
from flask import current_app
from database.select import select_list
from database.DBcm import DBContextManager
from lab3.query_bp.model_route import QueryResponse

def model_visit_list(user_dict, sql_provider):
    try:
        value = date.fromisoformat(user_dict.get('selected_date', date.today().isoformat()))
    except ValueError:
        return QueryResponse([], 'Укажите корректную дату приёма.', False)
    try:
        return QueryResponse(select_list(sql_provider.get('visit_list.sql'), [value]), '', True)
    except psycopg2.Error:
        return QueryResponse([], 'Ошибка при обращении к базе данных.', False)

def model_visit_confirm(schedule_id, sql_provider):
    try:
        rows = select_list(sql_provider.get('visit_confirm.sql'), [schedule_id])
    except psycopg2.Error:
        return QueryResponse(None, 'Ошибка при обращении к базе данных.', False)
    if not rows:
        return QueryResponse(None, 'Запись расписания не найдена.', False)
    return QueryResponse(rows[0], '', True)

def model_visit_save(schedule_id, sql_provider):
    try:
        with DBContextManager(current_app.config['db_config']) as cursor:
            cursor.execute(sql_provider.get('lock_visit.sql'), [schedule_id])
            visit = cursor.fetchone()
            if not visit:
                return QueryResponse(None, 'Запись расписания не найдена.', False)
            doctor_id, card_number, visit_date, visited, dismissal_date = visit
            if visited:
                return QueryResponse(None, 'Явка уже зарегистрирована. Повторная запись не создана.', False)
            if dismissal_date and dismissal_date <= visit_date:
                return QueryResponse(None, 'Врач уволен. Обратитесь к заведующему.', False)
            # Посещение создаёт существующий триггер PostgreSQL при смене visited.
            cursor.execute(sql_provider.get('mark_visited.sql'), [schedule_id])
            cursor.execute(sql_provider.get('created_record.sql'))
            record_id = cursor.fetchone()[0]
        return QueryResponse({'record_id': record_id, 'selected_date': visit_date.isoformat()}, '', True)
    except psycopg2.Error:
        return QueryResponse(None, 'Ошибка при обращении к базе данных. Явка не сохранена.', False)


def model_visit_cancel(schedule_id, sql_provider):
    try:
        with DBContextManager(current_app.config['db_config']) as cursor:
            cursor.execute(sql_provider.get('lock_visit.sql'), [schedule_id])
            visit = cursor.fetchone()
            if not visit:
                return QueryResponse(None, 'Запись расписания не найдена.', False)
            doctor_id, card_number, visit_date, visited, dismissal_date = visit
            if not visited:
                return QueryResponse(None, 'Отметка явки уже отсутствует.', False)
            # Триггер удаления использует врача, карту и дату, а не id приёма.
            # Проверяем все записи, которые он может удалить.
            cursor.execute(sql_provider.get('cancel_records.sql'), [doctor_id, card_number, visit_date])
            records = cursor.fetchall()
            if len(records) != 1:
                return QueryResponse(None, 'Нельзя однозначно определить посещение для отмены. Обратитесь к заведующему.', False)
            if any(value and str(value).strip() for value in records[0][1:]):
                return QueryResponse(None, 'Отменить явку нельзя: врач уже заполнил запись о посещении.', False)
            cursor.execute(sql_provider.get('other_visits.sql'), [doctor_id, card_number, visit_date, schedule_id])
            if cursor.fetchone()[0]:
                return QueryResponse(None, 'У пациента есть другой отмеченный приём у этого врача в тот же день. Отмена неоднозначна.', False)
            # Существующий триггер удалит пустое посещение в этой же транзакции.
            cursor.execute(sql_provider.get('cancel_visited.sql'), [schedule_id])
        return QueryResponse({'selected_date': visit_date.isoformat()}, '', True)
    except psycopg2.Error:
        return QueryResponse(None, 'Ошибка при обращении к базе данных. Отметка явки не отменена.', False)
