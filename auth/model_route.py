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


def model_auth_api(user_dict, auth_url):
    import requests

    login = user_dict.get('login', '').strip()
    password = user_dict.get('pass', '')
    if not login or not password:
        return None, 'Введите логин и пароль.', 400

    try:
        response = requests.get(auth_url, auth=(login, password), timeout=5)
        if response.status_code == 401:
            return None, 'Неверный логин или пароль.', 401
        response.raise_for_status()
        user = response.json()
    except (requests.RequestException, ValueError):
        return None, 'Сервис входа временно недоступен.', 503

    if not isinstance(user, dict) or not isinstance(user.get('user_id'), int) or not isinstance(user.get('user_group'), str):
        return None, 'Сервис входа временно недоступен.', 503

    return (user['user_id'], user['user_group']), '', 200
