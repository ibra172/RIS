from dataclasses import dataclass
from database.select import select_list

@dataclass
class ProductInfoResponse:
    result: tuple
    error_message: str
    status: bool

def model_route(user_dict, sql_provider):
    error_message = ''
    status = True
    if 'prod_category' not in user_dict:
        error_message = 'category not found'
        result = ()
        return ProductInfoResponse(result, error_message=error_message, status=False)

    _sql = sql_provider.get('schedule.sql')
    user_list = [user_dict.get('prod_category')]
    result = select_list(_sql, user_list)
    if not result:
        error_message = 'Нет товаров заданной категории'
        status = False
    return ProductInfoResponse(result=result, error_message=error_message, status=status)
