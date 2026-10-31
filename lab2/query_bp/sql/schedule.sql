SELECT s.date_and_time,
       s.cabinet_num,
       d.full_name,
       p.full_name
FROM public.schedule s
JOIN public.doctor d ON d.id = s.doctor_id
JOIN public.patient p ON p.card_number = s.medical_card_number
WHERE s.date_and_time::date = %s
ORDER BY s.date_and_time;