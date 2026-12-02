"""Build district-level Attainment 8 comparisons from official aggregate DfE cells."""
import argparse,csv,math,statistics
from pathlib import Path
from common import raw,read_csv,csvout,receipt,panel,dump,finite
BASE=Path(__file__).resolve().parent
SOURCE='https://api.education.gov.uk/statistics/v1/data-sets/18e39901-e1a0-3b70-aeae-b3fe542fcf1c/csv?dataSetVersion=2.0.1'
CATALOG='https://explore-education-statistics.service.gov.uk/data-catalogue/data-set/7821efa4-46a2-4de7-9392-8e3a412c75c6'
PERIOD='202425'
GROUPS=['Disadvantaged','Not known to be disadvantaged']
MINIMUM=50

def extract(d):
    rows=[]
    for r in read_csv(d):
        if (r['time_period'],r['geography_basis'],r['breakdown_topic'],r['establishment_type_group'])!=(PERIOD,'Pupil residency','Disadvantage status','All state-funded'):continue
        if r['geographic_level'] not in ('National','Local authority district') or r['disadvantage_status'] not in GROUPS:continue
        rows.append(dict(area=r['lad_name'] if r['geographic_level']!='National' else 'England',
                         code=r['lad_code'] if r['geographic_level']!='National' else r['country_code'],
                         region=r['region_name'],group=r['disadvantage_status'],n=r['pupil_count'],average=r['attainment8_average'],total=r['attainment8_sum'],vintage=r['version']))
    return sorted(rows,key=lambda r:(r['code'],r['group']))

def numeric(v):
    if v in {'c','x','z','u','low','',':','[c]','[x]','[z]'}:return None
    return finite(v)

def analyse(rawrows,minimum=MINIMUM):
    keys={}
    for r in rawrows:
        key=(r['code'],r['group'])
        if key in keys or not r['code'] or not r['area']:raise ValueError('Duplicate or missing area key')
        keys[key]=r
    out=[]
    for code in sorted({c for c,_ in keys}):
        pair=[keys.get((code,g)) for g in GROUPS]
        if any(a is None for a in pair):raise ValueError(f'Missing comparison cells for {code}')
        names={a['area'] for a in pair}
        if len(names)!=1 or len({a['vintage'] for a in pair})!=1:raise ValueError('Pair metadata differs')
        n=[numeric(a['n']) for a in pair]
        av=[numeric(a['average']) for a in pair]
        totals=[numeric(a['total']) for a in pair]
        for i in range(2):
            if n[i] is not None and (n[i]<0 or n[i]%1):raise ValueError('Count invalid')
            if av[i] is not None and not 0<=av[i]<=90:raise ValueError('Score invalid')
            if n[i] and totals[i] is not None and av[i] is not None and not math.isclose(totals[i]/n[i],av[i],abs_tol=.065):raise ValueError(f'Reported cohort and score total do not reconcile: {code}')
        enough=all(v is not None and v>=minimum for v in n) and all(v is not None for v in av)
        out.append(dict(area=names.pop(),code=code,region=pair[0]['region'],release_status=pair[0]['vintage'],
                        disadvantaged_n=int(n[0]) if enough else None,comparison_n=int(n[1]) if enough else None,
                        disadvantaged_avg=av[0] if enough else None,comparison_avg=av[1] if enough else None,
                        gap=round(av[1]-av[0],1) if enough else None,
                        status='Included' if enough else 'Suppressed or below minimum'))
    national=[r for r in out if r['code']=='E92000001']
    if len(out)<280 or len(national)!=1 or national[0]['gap'] is None:raise ValueError('Unexpected coverage')
    districts=[r for r in out if r['code']!='E92000001']
    return national[0],sorted(districts,key=lambda r:(r['gap'] is None,-(r['gap'] or 0),r['area']))

def build():
    rows=list(read_csv((BASE/'source.csv').read_bytes()))
    n,out=analyse(rows);valid=[r for r in out if r['gap'] is not None]
    other=[r for r in analyse(rows,100)[1] if r['gap'] is not None]
    stats=dict(academic_year='2024/25',minimum_pupils_per_cohort=MINIMUM,areas=len(out),included=len(valid),withheld=len(out)-len(valid),national=n,unweighted_district_median_gap=statistics.median(r['gap'] for r in valid),sensitivity_min_100=dict(included=len(other),median_gap=statistics.median(r['gap'] for r in other)))
    csvout(BASE/'data.csv',out);dump(BASE,stats)
    panel(BASE,'England school attainment gaps','Which districts warrant a closer look at disadvantage in GCSE attainment? 2024/25, based on pupil residence.',
       [('England Attainment 8 gap',f"{n['gap']:.1f} points"),('Districts with comparable cohorts',f"{len(valid)} / {len(out)}"),('Typical district gap',f"{stats['unweighted_district_median_gap']:.1f} points")],out,
       [('area','District'),('region','Region'),('gap','Gap (points)'),('disadvantaged_avg','Disadvantaged score'),('comparison_avg','Comparison score'),('disadvantaged_n','Disadvantaged n'),('comparison_n','Comparison n'),('status','Status')],
       ['Gap is average Attainment 8 for pupils not known to be disadvantaged minus the average for disadvantaged pupils. The comparison category is not equivalent to a confirmed absence of disadvantage.',
        'Both published groups must have at least 50 pupils; provider suppression is retained. England is the official national reference, not an average of district averages.',
        f"At a minimum of 100 pupils per group, {len(other)} districts remain and the median gap is {stats['sensitivity_min_100']['median_gap']:.1f} points.",
        'A descriptive cohort difference, not a school effect, causal estimate or individual prediction. No pupil-level data.'], [('DfE dataset',CATALOG)])
    print(stats)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--refresh',action='store_true');ap.add_argument('--source');a=ap.parse_args()
    if a.refresh:
        data=raw(a.source,SOURCE);csvout(BASE/'source.csv',extract(data));receipt(BASE,[(SOURCE,data)],'Pinned DfE API v2.0.1; 2024/25 resident-pupil national and district aggregates, direct published disadvantage, not area IMD.')
    build()
