from database.select import select_list

def model_schedule(selected_date, sql_provider):
    sql = sql_provider.get('schedule.sql')
    return select_list(sql, [selected_date])

def model_doctors_count(sql_provider):
    sql = sql_provider.get('doctors_count.sql')
    return select_list(sql, [])
