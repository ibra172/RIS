from auth_service.database.DBcm import DBContextManager
from flask import current_app

def select_list(_sql, params: list) -> tuple:
    with DBContextManager(current_app.config["db_config"]) as cursor:
        result = None
        if cursor is None:
            raise ValueError("Курсор не создан")
        else:
            cursor.execute(_sql, params)
            result = cursor.fetchall()
        return result

def select_dict(_sql, user_dict: dict) -> tuple:
    user_list = []
    for key in user_dict:
        user_list.append(user_dict[key])
    result = select_list(_sql, user_list)
    return result
