SELECT s.doctor_id,s.medical_card_number,s.date_and_time::date,
s.visited,d.dismissal_date FROM public.schedule s JOIN public.doctor d ON d.id=s.doctor_id
WHERE s.id=%s FOR UPDATE OF s FOR SHARE OF d;
