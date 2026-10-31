from database.select import select_list


def model_auth(user_dict, sql_provider):
    login = user_dict.get('login', '')
    password = user_dict.get('pass', '')

    if not login or not password:
        return None

    sql = sql_provider.get('internal_user.sql')
    result = select_list(sql, [login, password])

    if not result:
        return None

    return result[0]  # первая строка результата SQL-запроса
