import csv, os, math

root = r'C:\Users\qwarm\.gemini\antigravity\scratch\education-track-data'

def read_csv(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f))

errors = []

dim = read_csv(os.path.join(root, 'data', 'processed', 'dim_country.csv'))
iso3s = [r['iso3'] for r in dim]
dups = [x for x in set(iso3s) if iso3s.count(x) > 1]
if dups:
    errors.append('dim_country duplicates: ' + str(dups))
blanks = [r for r in dim if not r['region'] or not r['income_group']]
if blanks:
    errors.append('dim_country blank region/income: ' + str(len(blanks)) + ' rows')

yearly = read_csv(os.path.join(root, 'data', 'processed', 'fact_edu_yearly.csv'))
keys = [(r['iso3'], r['year']) for r in yearly]
dup_keys = [x for x in set(keys) if keys.count(x) > 1]
if dup_keys:
    errors.append('fact_edu_yearly duplicate (iso3,year): ' + str(dup_keys[:5]))

latest = read_csv(os.path.join(root, 'data', 'processed', 'fact_edu_latest.csv'))
l_iso3s = [r['iso3'] for r in latest]
l_dups = [x for x in set(l_iso3s) if l_iso3s.count(x) > 1]
if l_dups:
    errors.append('fact_edu_latest duplicates: ' + str(l_dups))

if errors:
    for e in errors:
        print('FAIL: ' + e)
else:
    print('All validation checks passed.')
    print('  dim_country:      ' + str(len(dim)) + ' rows')
    print('  fact_edu_yearly:  ' + str(len(yearly)) + ' rows')
    print('  fact_edu_latest:  ' + str(len(latest)) + ' rows')
    for iso in ['NGA', 'IND', 'GBR']:
        s = next((r for r in latest if r['iso3'] == iso), None)
        if s:
            print('  ' + iso + ': out_of_school_total=' + str(s['out_of_school_total'])
                  + ' | lays=' + str(s['lays'])
                  + ' | primary_to_secondary_drop_pp=' + str(s['primary_to_secondary_drop_pp'])
                  + ' | est_spend_per_sec_student_usd=' + str(s['est_spend_per_sec_student_usd']))
