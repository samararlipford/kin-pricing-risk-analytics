SELECT state,month,SUM(quotes),SUM(binds),SUM(renewal_due),SUM(renewed),SUM(earned_premium),SUM(incurred_loss),SUM(expenses) FROM cohorts GROUP BY state,month ORDER BY state,month;
