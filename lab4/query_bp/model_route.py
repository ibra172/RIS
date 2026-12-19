from dataclasses import dataclass
from datetime import date
import psycopg2
from database.select import select_list

@dataclass
class QueryResponse:
    result: object
    error_message: str
    status: bool

def execute_query(sql_provider, sql_name, params):
    try:
        result = select_list(sql_provider.get(sql_name), params)
    except psycopg2.Error:
        return QueryResponse([], 'Ошибка при обращении к базе данных.', False)
    if not result:
        return QueryResponse([], 'По заданным параметрам данные не найдены.', False)
    return QueryResponse(result, '', True)

def model_schedule(user_dict, sql_provider):
    try:
        selected_date = date.fromisoformat(user_dict.get('selected_date', ''))
    except ValueError:
        return QueryResponse([], 'Укажите корректную дату приёма.', False)
    return execute_query(sql_provider, 'schedule.sql', [selected_date])

def model_doctors_count(sql_provider):
    return execute_query(sql_provider, 'doctors_count.sql', [])
