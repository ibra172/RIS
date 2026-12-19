SELECT COUNT(*) FROM public.schedule
WHERE doctor_id=%s AND medical_card_number=%s AND date_and_time::date=%s
  AND id<>%s AND visited=true;
