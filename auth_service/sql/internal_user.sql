SELECT user_id, user_group
FROM public.internal_user
WHERE login = %s AND password = %s;