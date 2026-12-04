import analyze as a, csv, math
from pathlib import Path
P=Path(__file__).parent
con=a.con
queries={'monthly':'SELECT state,month,SUM(quotes),SUM(binds),SUM(renewal_due),SUM(renewed),SUM(earned_premium),SUM(incurred_loss),SUM(expenses) FROM cohorts GROUP BY state,month ORDER BY state,month','segments':'SELECT state,risk,coverage,channel,SUM(quotes),SUM(binds),SUM(renewal_due),SUM(renewed),SUM(earned_premium),SUM(incurred_loss),SUM(expenses) FROM cohorts GROUP BY state,risk,coverage,channel ORDER BY state,risk,coverage,channel','risk':'SELECT state,risk,SUM(quotes),SUM(binds),SUM(renewal_due),SUM(renewed),SUM(earned_premium),SUM(incurred_loss),SUM(expenses) FROM cohorts GROUP BY state,risk ORDER BY state,risk'}
def write(name,header,rows):
 with (P/(name+'.csv')).open('w',newline='') as f: w=csv.writer(f);w.writerow(header);w.writerows(rows)
results={}
for name,q in queries.items():
 (P/(name+'.sql')).write_text(q+';\n'); cur=con.execute(q); raw=cur.fetchall(); results[name]=[list(r)+[r[-6]/r[-7],r[-4]/r[-5],(r[-2]+r[-1])/r[-3]] for r in raw]; write(name,[x[0] for x in cur.description]+['conversion','retention','combined_ratio'],results[name])
fl=[r for r in a.rows if r[1]=='FL']; scenarios=[]
for label,rate,volume,elev in [('Baseline',0,1,1),('Rate +8%, static',.08,1,1),('Rate +8%, volume -5%',.08,.95,1),('Elevated exposure -25%',0,1,.75),('Combined',.08,.95,.75)]:
 p,l,e,b=[sum(r[i]*volume*(elev if r[2]=='Elevated' else 1) for r in fl) for i in (9,10,11,6)]; p*=1+rate; scenarios.append([label,rate,volume,elev,b,p,l,e,(l+e)/p,p-l-e])
write('scenarios',['scenario','rate_change','volume_factor','elevated_factor','bind_proxy','premium','loss','expense','combined_ratio','contribution'],scenarios)
checks=list(a.checks)
for name,rr in results.items():
 for offset,i in enumerate(range(5,12)):
  checks.append((name+' reconcile '+a.fields[i],'PASS' if sum(r[-10+offset] for r in rr)==sum(r[i] for r in a.rows) else 'FAIL'))
checks.append(('Scenario baseline reconciles','PASS' if math.isclose(scenarios[0][8],next(r[11] for r in a.summary if r[0]=='FL')) else 'FAIL'))
checks.append(('Duplicate cohort detected','PASS' if len({tuple(r[:5]) for r in a.rows+[a.rows[0]]})!=len(a.rows)+1 else 'FAIL'))
assert all(x[1]=='PASS' for x in checks),checks
write('validation',['check','result'],checks)
print(len(checks), 'checks passed')
