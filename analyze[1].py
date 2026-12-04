import csv, sqlite3, pathlib, math
P=pathlib.Path(__file__).parent
# Fictional monthly aggregate cohorts, not actual insurance data.
fields=['month','state','risk','coverage','channel','quotes','binds','renewal_due','renewed','earned_premium','incurred_loss','expenses']
rows=[]
for m in range(1,7):
 for state,base,conv,loss in [('NC',1000,.22,.48),('SC',800,.20,.62),('FL',1200,.16,.82)]:
  for risk in ['Standard','Elevated']:
   for channel in ['Direct','Partner']:
    for coverage in ['Basic','Plus']:
     q=round(base*(1+.025*m)*(1 if risk=='Standard' else .55)*(1 if channel=='Direct' else .65)*(1 if coverage=='Basic' else .7))
     b=round(q*(conv+(.02 if channel=='Direct' else 0)-(.025 if risk=='Elevated' else 0)-(.01 if coverage=='Plus' else 0)))
     due=round(q*.4); renewed=round(due*(.84 if state!='FL' else .76)); premium=round((b+renewed)* (180 if coverage=='Basic' else 230)*(1.2 if risk=='Elevated' else 1))
     incurred=round(premium*(loss+(.12 if risk=='Elevated' else 0)+(.01*m if state=='FL' else 0))); expense=round(premium*.25)
     rows.append([f'2026-{m:02}',state,risk,coverage,channel,q,b,due,renewed,premium,incurred,expense])
with (P/'synthetic_cohorts.csv').open('w',newline='') as f: w=csv.writer(f);w.writerow(fields);w.writerows(rows)
# Load and validate inputs before aggregation.
def valid(r):
 return len(r)==12 and r[1] in ('NC','SC','FL') and r[2] in ('Standard','Elevated') and r[3] in ('Basic','Plus') and r[4] in ('Direct','Partner') and all(type(x)==int and x>=0 for x in r[5:]) and r[6]<=r[5] and r[8]<=r[7] and r[9]>0
assert all(map(valid,rows)); assert len({tuple(r[:5]) for r in rows})==len(rows)
con=sqlite3.connect(':memory:'); con.execute('CREATE TABLE cohorts ('+','.join(f'{x} '+('TEXT' if i<5 else 'INTEGER') for i,x in enumerate(fields))+')');con.executemany('INSERT INTO cohorts VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',rows)
con.execute('CREATE TABLE markets(state TEXT PRIMARY KEY, region TEXT)');con.executemany('INSERT INTO markets VALUES (?,?)',[('NC','Carolinas'),('SC','Carolinas'),('FL','Florida')])
query=(P/'state_summary.sql').read_text(); cur=con.execute(query); summary=cur.fetchall()
with (P/'state_summary.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow([x[0] for x in cur.description]);w.writerows(summary)
checks=[]
def check(name,ok):checks.append((name,'PASS' if ok else 'FAIL'));assert ok,name
check('144 unique cohorts',len(rows)==144 and len({tuple(r[:5]) for r in rows})==144)
check('All rows valid',all(map(valid,rows)))
for i,name in enumerate(fields[5:],5):check('SQL vs Python '+name,sum(r[i] for r in rows)==sum(r[i-3] for r in summary))
for idx,val in [(6,999999),(8,999999),(9,0),(10,-1),(1,'XX')]:
 bad=rows[0].copy();bad[idx]=val;check('Reject invalid '+fields[idx],not valid(bad))
check('Weighted conversion',all(math.isclose(r[9],r[3]/r[2]) for r in summary))
check('Combined ratio',all(math.isclose(r[11],(r[7]+r[8])/r[6]) for r in summary))
with (P/'validation.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['check','result']);w.writerows(checks)
print(summary);print(len(checks),'checks passed')
