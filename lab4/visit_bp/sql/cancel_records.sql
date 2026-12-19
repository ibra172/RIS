SELECT id, diagnosis, complaints, appointments
FROM public.record
WHERE doctor_id=%s AND medical_card_number=%s AND "date"=%s
FOR UPDATE;
