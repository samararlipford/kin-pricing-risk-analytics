SELECT state,risk,SUM(quotes),SUM(binds),SUM(renewal_due),SUM(renewed),SUM(earned_premium),SUM(incurred_loss),SUM(expenses) FROM cohorts GROUP BY state,risk ORDER BY state,risk;
