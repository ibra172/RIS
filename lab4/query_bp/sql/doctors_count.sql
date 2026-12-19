SELECT dep.department_name, COUNT(d.id)
FROM public.department dep
LEFT JOIN public.doctor d ON d.department_id=dep.department_id AND d.dismissal_date IS NULL
GROUP BY dep.department_id, dep.department_name ORDER BY dep.department_name;
