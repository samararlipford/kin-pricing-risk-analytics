SELECT c.state, m.region, SUM(quotes) AS quotes, SUM(binds) AS binds,
 SUM(renewal_due) AS renewal_due, SUM(renewed) AS renewed,
 SUM(earned_premium) AS earned_premium, SUM(incurred_loss) AS incurred_loss,
 SUM(expenses) AS expenses,
 1.0*SUM(binds)/NULLIF(SUM(quotes),0) AS conversion,
 1.0*SUM(renewed)/NULLIF(SUM(renewal_due),0) AS retention,
 1.0*(SUM(incurred_loss)+SUM(expenses))/NULLIF(SUM(earned_premium),0) AS combined_ratio
FROM cohorts c JOIN markets m ON c.state=m.state
WHERE month BETWEEN '2026-01' AND '2026-06'
GROUP BY c.state,m.region ORDER BY c.state;
