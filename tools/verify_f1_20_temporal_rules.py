"""F1.20 isolated calendar prototype. Synthetic examples only; not active import/inclusion code."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from calendar import monthrange
from pathlib import Path
from zoneinfo import ZoneInfo
import copy
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
PASS,FAIL,REVIEW='PASS','FAIL','REVIEW'

@dataclass(frozen=True)
class Span:
    lo: date
    hi: date
    precision: str='day'
    def __post_init__(self):
        if self.lo>self.hi: raise ValueError('inverted date interval')
    def export(self):return {'lo':self.lo.isoformat(),'hi':self.hi.isoformat(),'precision':self.precision}

def span(value):
    if isinstance(value,Span): return value
    if isinstance(value,(tuple,list)):
        if len(value)!=2: raise ValueError('date interval requires exactly two bounds')
        return Span(date.fromisoformat(value[0]),date.fromisoformat(value[1]),'interval')
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):
        d=date.fromisoformat(value);return Span(d,d)
    if re.fullmatch(r'\d{4}-\d{2}',value):
        y,m=map(int,value.split('-'));return Span(date(y,m,1),date(y,m,monthrange(y,m)[1]),'month')
    if re.fullmatch(r'\d{4}',value):
        y=int(value);return Span(date(y,1,1),date(y,12,31),'year')
    raise ValueError('unsupported date precision; do not invent a midpoint')

def add_months(d,n):
    if not isinstance(d,date) or isinstance(d,datetime) or type(n) is not int:raise ValueError('civil date and integer months required')
    q=d.year*12+d.month-1+n;y,m=divmod(q,12);m+=1
    return date(y,m,min(d.day,monthrange(y,m)[1]))

def response_day(timestamp,study_timezone):
    if not study_timezone:raise ValueError('administration timezone unresolved')
    d=datetime.fromisoformat(timestamp.replace('Z','+00:00'))
    if d.tzinfo is None or d.utcoffset() is None:raise ValueError('naive/ambiguous timestamp requires review')
    v=d.astimezone(ZoneInfo(study_timezone)).date();return Span(v,v,'verified_timestamp_day')

def combine(values):
    return FAIL if FAIL in values else REVIEW if REVIEW in values else PASS

def duration_cut(start,endpoint):
    if endpoint.lo<start.hi:return REVIEW
    if endpoint.lo>=add_months(start.hi,3):return PASS
    if endpoint.hi<add_months(start.lo,3):return FAIL
    return REVIEW

def recency_cut(end,response):
    if response.lo<end.hi:return REVIEW
    if response.hi<=add_months(end.lo,12):return PASS
    if response.lo>add_months(end.hi,12):return FAIL
    return REVIEW

def individual(m):
    if m.get('state') not in ('current','ended'):return {'status':REVIEW,'reason':'state unresolved'}
    try:
        i=span(m['start']);r=span(m['response'])
        endpoint=span(m['end']) if m['state']=='ended' else r
    except (KeyError,ValueError,TypeError):
        return {'status':REVIEW,'reason':'date unresolved or invalid'}
    if r.lo != r.hi or (m['state']=='current' and m.get('end')):
        return {'status':REVIEW,'reason':'response day or current status unresolved'}
    checks={'minimum_3_calendar_months':duration_cut(i,endpoint)}
    if m['state']=='ended':checks['maximum_12_calendar_months_at_own_response']=recency_cut(endpoint,r)
    return {'status':combine(list(checks.values())),'checks':checks,'start':i.export(),'endpoint':endpoint.export(),
            'response':r.export(),'satisfaction_scope':'relacion_completa'}

def overlap(a,b):return max(a.lo,b.lo)<=min(a.hi,b.hi)

def pair(a,b):
    members=[a,b];results=[individual(m) for m in members];issues=[]
    if any(x['status']==REVIEW and 'checks' not in x for x in results):issues.append('unresolved individual chronology/date')
    if a.get('state')!=b.get('state'):issues.append('state disagreement')
    if not a.get('episode_id') or a.get('episode_id')!=b.get('episode_id') or not all(m.get('same_episode_confirmed') is True for m in members):issues.append('common episode not confirmed')
    if any(m.get('state_at_response',m.get('state'))!=m.get('state') for m in members):issues.append('relationship status inconsistent at response')
    if any(m.get('reconciliation') and not m.get('episode_resolved') for m in members):issues.append('reconciliation/episode unresolved')
    try:
        if not overlap(span(a['start']),span(b['start'])):issues.append('start anchors incompatible; no average/union exclusion')
        if a['state']==b['state']=='ended':
            if not overlap(span(a['end']),span(b['end'])):issues.append('breakup anchors incompatible; no average/union exclusion')
            if not a.get('event_id') or a.get('event_id')!=b.get('event_id') or not all(m.get('same_event_confirmed') is True for m in members):issues.append('same breakup event not confirmed')
    except (KeyError,ValueError,TypeError):issues.append('shared anchors unresolved')
    eligibility=REVIEW if issues else combine([r['status'] for r in results])
    # Eligibility concerns dates and the episode only. S15 consent to rate and
    # S16 completeness are checked separately and never inferred from dates.
    return {'eligibility_cut_status':eligibility,'overall_temporal_status':eligibility,
            'individual':results,'review_reasons':issues,
            'member_anchor_intervals_preserved':True,'satisfaction_scope':'relacion_completa',
            'memory_validated':False,'full_inclusion_or_collection_authorized':False}


def member(state='ended',start='2024-08-31',end='2024-12-01',response='2025-12-01',**updates):
    m={'state':state,'start':start,'end':end if state=='ended' else None,'response':response,
       'episode_id':'fictitious-episode','event_id':'fictitious-breakup',
       'same_episode_confirmed':True,'same_event_confirmed':True,
       'state_at_response':state,'reconciliation':False,'episode_resolved':False}
    m.update(updates);return m


def run_checks():
    cases=[]
    def case(name,a,b,expected):
        out=pair(a,b)
        assert out['eligibility_cut_status']==expected,(name,out)
        assert out['satisfaction_scope']=='relacion_completa'
        cases.append({'id':name,'A':a,'B':b,'expected_eligibility':expected,'result':out})
    c=member('current',start='2025-08-31',response='2025-11-30')
    case('current_minimum_exact_anniversary',c,{**c,'response':'2025-12-02'},PASS)
    case('current_one_day_before', {**c,'response':'2025-11-29'},c,FAIL)
    case('current_different_response_days',c,{**c,'response':'2025-12-15'},PASS)
    case('current_response_day_unknown',{**c,'response':'2025-12'},c,REVIEW)
    e=member(start='2025-08-31',end='2025-11-30',response='2025-12-01')
    case('ended_minimum_exact_anniversary',e,e,PASS)
    case('ended_minimum_one_day_short',{**e,'end':'2025-11-29'},{**e,'end':'2025-11-29'},FAIL)
    e12=member()
    case('twelve_months_inclusive_both',e12,e12,PASS)
    case('late_B_cannot_use_A_response_day',e12,{**e12,'response':'2025-12-02'},FAIL)
    leap=member(start='2023-10-01',end='2024-02-29',response='2025-02-28')
    case('leap_breakup_last_allowed_day',leap,leap,PASS)
    case('leap_breakup_day_after_cutoff',leap,{**leap,'response':'2025-03-01'},FAIL)
    noninverse=member(start='2022-10-01',end='2023-02-28',response='2024-02-29')
    case('inverse_subtraction_is_not_equivalent',noninverse,noninverse,FAIL)
    case('response_before_claimed_breakup',{**e12,'response':'2024-11-30'},e12,REVIEW)
    case('start_after_claimed_end',{**e,'start':'2025-12-01'},{**e,'start':'2025-12-01'},REVIEW)
    case('missing_date',{**e,'start':None},e,REVIEW)
    case('invalid_interval_arity',{**e,'start':['2025-08-31']},e,REVIEW)
    case('approximate_start_robust_pass',{**e,'start':'2025-08'},{**e,'start':'2025-08'},PASS)
    mix=member(start='2025-09',end='2025-12-15',response='2025-12-20')
    case('approximate_start_crosses_minimum',mix,mix,REVIEW)
    short=member(start='2025-10',end='2025-12-01',response='2025-12-02')
    case('approximate_start_definitely_short',short,short,FAIL)
    approx=member(start='2024-01-01',end=('2024-04-28','2024-04-30'),response='2025-04-29')
    case('approximate_breakup_crosses_maximum',approx,approx,REVIEW)
    approx2=member(start='2024-01-01',end='2025-03',response='2025-12-01')
    case('approximate_breakup_event_relative_pass',approx2,approx2,PASS)
    case('approximate_different_precision_same_event',approx2,{**approx2,'end':('2025-03-10','2025-03-20')},PASS)
    case('approximate_event_not_confirmed',approx2,{**approx2,'same_event_confirmed':False},REVIEW)
    case('disagreement_not_averaged_or_union_excluded',e,{**e,'start':'2025-09-01'},REVIEW)
    case('breakup_disagreement_not_union_excluded',e12,{**e12,'end':'2024-12-02','response':'2025-12-02'},REVIEW)
    case('unresolved_reconciliation',{**c,'reconciliation':True},{**c,'reconciliation':True},REVIEW)
    resumed=member('current',start='2025-11-01',response='2025-12-01',reconciliation=True,episode_resolved=True)
    case('selected_resumed_episode_not_cumulative_old_start',resumed,resumed,FAIL)
    case('state_disagreement_at_response',c,{**c,'state_at_response':'ended'},REVIEW)
    ra=response_day('2025-12-01T22:59:00Z','Europe/Madrid')
    rb=response_day('2025-12-01T23:00:00Z','Europe/Madrid')
    case('UTC_midnight_local_A_B',{**e12,'response':ra.export()['lo']},{**e12,'response':rb.export()['lo']},FAIL)
    a_s={**e12,'satisfaction_fictitious':0};b_s={**e12,'satisfaction_fictitious':1}
    case('different_satisfaction_not_a_temporal_disagreement',a_s,b_s,PASS)
    checks={}
    def check(name,value):
        checks[name]=bool(value)
        assert value,name
    for d,n,expected in [('2025-01-31',3,'2025-04-30'),('2024-02-29',12,'2025-02-28'),('2023-02-28',12,'2024-02-28'),('2023-11-30',3,'2024-02-29'),('2025-05-31',3,'2025-08-31'),('2000-02-29',12,'2001-02-28')]:
        check('calendar_'+d+'_'+str(n),add_months(date.fromisoformat(d),n)==date.fromisoformat(expected))
    d=date(2025,1,31);iterated=d
    for _ in range(3):iterated=add_months(iterated,1)
    check('direct_month_anniversary_not_iterated_clipping',add_months(d,3)!=iterated and iterated==date(2025,4,28))
    check('minimum_not90days',add_months(d,3)!=d+timedelta(days=90))
    check('maximum_not365days',add_months(date(2023,3,1),12)!=date(2023,3,1)+timedelta(days=365))
    check('backward_month_subtraction_not_inverse',date(2023,2,28)>=add_months(date(2024,2,29),-12))
    check('current_uses_own_day',individual(c)['endpoint']['lo']==c['response'])
    check('ended_uses_breakup',individual(e)['endpoint']['lo']==e['end'])
    check('no_fixed_window',all('candidate_window' not in x for row in cases for x in row['result']['individual']))
    for value,zone in [('2025-10-26T02:30:00','Europe/Madrid'),('2025-12-01T23:00:00Z',None)]:
        try:response_day(value,zone)
        except (ValueError,TypeError):ok=True
        else:ok=False
        check('timestamp_requires_offset_and_zone_'+str(zone),ok)
    try:span('2025-02-29')
    except ValueError:ok=True
    else:ok=False
    check('invalid_civil_date_not_repaired',ok)
    # Compare interval endpoint rule with explicit all-days enumeration for small synthetic spans.
    start=span(('2025-08-29','2025-08-31'));end=span(('2025-11-29','2025-11-30'))
    truth=[date.fromordinal(e)>=add_months(date.fromordinal(i),3) for i in range(start.lo.toordinal(),start.hi.toordinal()+1) for e in range(end.lo.toordinal(),end.hi.toordinal()+1)]
    expected=PASS if all(truth) else FAIL if not any(truth) else REVIEW
    check('duration_endpoint_classification_matches_all_days',duration_cut(start,end)==expected)
    end=span(('2024-04-28','2024-04-30'));reply=span(('2025-04-29','2025-04-30'))
    truth=[date.fromordinal(d)<=add_months(date.fromordinal(e),12) for e in range(end.lo.toordinal(),end.hi.toordinal()+1) for d in range(reply.lo.toordinal(),reply.hi.toordinal()+1)]
    expected=PASS if all(truth) else FAIL if not any(truth) else REVIEW
    check('recency_endpoint_classification_matches_all_days',recency_cut(end,reply)==expected)
    return {'date':'2026-12-18','kind':'isolated_synthetic_calendar_engineering','rule_version':'F120-calendar-DEC-067',
            'confirmed_thresholds_months':{'minimum_duration':3,'maximum_since_breakup':12},
            'T1_working_direction_user_selected':'relacion_completa',
            'operational_calendar_and_endpoint_choices_proposed_not_tutor_ratified':True,
            'fictional_cases':cases,'case_count':len(cases),'checks':checks,'check_count':len(checks),
            'participants_read':False,'models_trained':False,'legacy_code_imported_or_changed':False,
            'recall_validated':False,'collection_ready':False,'timezone_in_examples':'Europe/Madrid, explicit illustrative configuration'}

if __name__=='__main__':
    result=run_checks();result['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out=ROOT/'docs/03_diseno_metodologico_y_datos/reglas_temporales/TEMPORAL_ENGINEERING_CHECK_2026-12-18.json';out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'cases_passed':result['case_count'],'checks_passed':result['check_count'],'output':str(out)},ensure_ascii=False))
