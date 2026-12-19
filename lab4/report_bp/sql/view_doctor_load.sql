SELECT dep.department_name, d.full_name, r.booked_number, r.patients_number,
       round(100.0 * r.patients_number / nullif(r.booked_number, 0), 1)::text
FROM public.report r
JOIN public.doctor d ON d.id = r.doctor_id
JOIN public.department dep ON dep.department_id = d.department_id
WHERE r.month = %s AND r.year = %s
ORDER BY dep.department_name, r.patients_number DESC, d.full_name, d.id;
