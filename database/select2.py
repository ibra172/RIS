from database.DBcm import DBContextManager
from flask import current_app

def select_list(_sql, user_list):
    with DBContextManager(current_app.config["db_config"]) as cursor:
        result = None
        if cursor is None:
            raise ValueError("Курсор не создан")
        else:
            cursor.execute(_sql, user_list)
            result = cursor.fetchall()
            schema = []
            for item in cursor.description:
                schema.append(item[0])
            print(schema)
    return result, schema

def select_dict(_sql, user_dict: dict):
    user_list = []
    for key in user_dict:  # формирует список параметров из входного словаря
        user_list.append(user_dict[key])
    result, schema = select_list(_sql, user_list)
    result_dict = []
    for item in result: # формирует выходной словарь
        result_dict.append(dict(zip(schema, item)))

    return result_dict
