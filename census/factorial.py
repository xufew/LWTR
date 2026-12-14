"""Paired scores on a fixed reference. Stratify by editor and omit entire RFCs."""
from collections import defaultdict,Counter
from itertools import product
from jobs import make,verify,scorer,models,save
from reference import seconds,summary
from historical import dump, all_pairs, ref as old_panel, r as original_archive
import json
from jobs import h

DECIDED=('pass','fail')
def name(cell):
    return '/'.join(cell)
def assigned(rows):
    ids={r['id']:r for r in rows}
    jobs=make(); replies=verify(jobs)
    by_job=[]; ratings=defaultdict(dict)
    totals=Counter(); stamps=[]; ids_of_errors=set()
    for x in old_panel.values():
        if {x['reference'],x['direct']}=={'pass','fail'}:ids_of_errors.add(x['id'])
    assert len(ids_of_errors)==4
    for j,r in zip(jobs,replies,strict=True):
        cell=(j['family'],j['method'],j['tier'])
        grade=scorer.grade(j['variant'],j['method'],j['packet'],r,j['wire']['model'])
        uid=j['uid']; item=ids[uid]
        assert uid not in ratings[cell]
        if grade['status']=='valid':assert r['provider_model']==j['wire']['model']
        def valid(axis):
            return grade[axis] if grade['status']=='valid' else None
        attempts=r['attempts']
        first=attempts[0]['started']; last=attempts[-1]['received_utc']
        for a,b in zip(attempts,attempts[1:]):
            assert a['rate_limited'] and seconds(a['received_utc'],b['started'])>=60*(1+attempts.index(a))-.02
        stamps.append((first,last))
        wall=seconds(first,last)
        assert wall>=0
        request_s=round(sum(x['seconds'] for x in attempts),6)
        unknown=sum(a['usage'] is None for a in attempts)
        tokens=sum(a['usage']['total_tokens'] for a in attempts if a['usage'])
        totals.update(dict(attempts=len(attempts),tokens=tokens,unknown_usage=unknown,limited_attempts=sum(a['rate_limited'] for a in attempts)))
        by_job.append(dict(job=j['job_id'],id=uid,event=item['event'],editor=item['editor'],family=cell[0],
            method=cell[1],tier=cell[2],archived=item['archived'],is_original_error=uid in ids_of_errors,
            reference=item['reference'],reference_repair=item['reference_repair'],fresh=item['timed'],
            status=grade['status'],joint=valid('joint'),repair=valid('repair'),attempts=len(attempts),
            tokens=tokens,unknown_usage=unknown,request_s=request_s,wall_s=wall))
        ratings[cell][uid]=by_job[-1]
        if cell[0]=='GLM' and cell[2]=='E0':
            item[cell[1]]=valid('joint')
            item[cell[1]+'_s']=wall
            item[cell[1]+'_request_s']=request_s
    # Paired repeatability on the original 96 identical public requests only.
    repeats=[]
    original=json.loads(original_archive.read('judge.replies.json'))
    prior={r['request_sha256']:r for r in original}
    assert len(prior)==96
    for j,r,record in zip(jobs,replies,by_job,strict=True):
        if j['family']!='GLM' or j['tier']!='E0' or j['uid'] not in old_panel:continue
        previous=prior[r['request_sha256']]
        assert previous['job_id']=='j-'+h(['judge-1214',j['method'],j['uid']])[:24]
        g=scorer.grade(j['variant'],j['method'],j['packet'],previous,j['wire']['model'])
        previous_grade=g['joint'] if g['status']=='valid' else None
        assert old_panel[j['uid']][j['method']]==previous_grade
        repeats.append(dict(id=j['uid'],method=j['method'],request_sha256=r['request_sha256'],
             previous_status=g['status'],previous=previous_grade,current_status=record['status'],current=record['joint'],
             same=previous_grade==record['joint'] and g['status']==record['status']))
    assert len(repeats)==96
    dump('repeat.csv',repeats)
    totals.update(dict(identical_inputs=len(repeats),same_joint_and_status=sum(x['same'] for x in repeats)))
    assert set(ratings)==set(product(models,['direct','structured'],['E0','E1']))
    assert all(set(m)==set(ids) for m in ratings.values())
    dump('predictions.csv',by_job)
    totals.update(dict(completed=sum(r['status']=='completed' for r in replies),
                valid=sum(x['status']=='valid' for x in by_job),
                serial_request_s=round(sum(x['request_s'] for x in by_job),6),serial_job_s=round(sum(x['wall_s'] for x in by_job),6),
                dispatch_window_s=seconds(min(x for x,y in stamps),max(y for x,y in stamps))))
    return ratings,dict(totals)

def tag(x,axis,reference):
    p=x[axis]; y=x[reference]
    if p is None:return 'invalid'
    if p=='unknown':return 'abstain'
    if y=='unknown':return 'unverified'
    return 'correct' if p==y else ('false_pass' if p=='pass' else 'false_reject')

def profile(items,axis='joint',reference='reference'):
    n=len(items)
    outcomes=('correct','false_pass','false_reject','abstain','invalid','unverified')
    c=Counter(tag(x,axis,reference) for x in items)
    assert n==sum(c[k] for k in outcomes)
    graded=c['correct']+c['false_pass']+c['false_reject']
    known=sum(x[reference] in DECIDED for x in items)
    return dict(N=n,settled=known,decided=sum(x[axis] in DECIDED for x in items),verified_decisions=graded,
        **{k:c[k] for k in outcomes},detected=sum(x[axis]==x[reference]=='fail' for x in items),
        supported_failures=sum(x[reference]=='fail' for x in items),
        first_four_passed=sum(x[axis]=='pass' and x['is_original_error'] for x in items),
        valid=sum(x['status']=='valid' for x in items),attempts=sum(x['attempts'] for x in items),
        coverage_known=round(graded/known,7) if known else None,
        agreement_given_decision=round(c['correct']/graded,7) if graded else None,
        known_tokens=sum(x['tokens'] for x in items),unknown_attempts=sum(x['unknown_usage'] for x in items),
        request_time=summary([x['request_s'] for x in items]),job_time=summary([x['wall_s'] for x in items]))

def contrast(a,b,filtered):
    # All counts represent texts. Agreement on the common set cannot capture lost coverage.
    common=[i for i in filtered if a[i]['reference'] in DECIDED and a[i]['joint'] in DECIDED and b[i]['joint'] in DECIDED]
    da=sum(a[i]['joint']==a[i]['reference'] and b[i]['joint']!=a[i]['reference'] for i in common)
    db=sum(b[i]['joint']==a[i]['reference'] and a[i]['joint']!=a[i]['reference'] for i in common)
    return dict(n=len(filtered),common=len(common),only_first_correct=da,only_second_correct=db,
                both_correct=sum(b[i]['joint']==a[i]['joint']==a[i]['reference'] for i in common),
                neither_correct=len(common)-da-db-sum(b[i]['joint']==a[i]['joint']==a[i]['reference'] for i in common),
                coverage_delta=sum(int(b[i]['joint'] in DECIDED)-int(a[i]['joint'] in DECIDED) for i in filtered if a[i]['reference'] in DECIDED),
                correct_delta=sum(int(tag(b[i],'joint','reference')=='correct')-int(tag(a[i],'joint','reference')=='correct') for i in filtered),
                mistake_delta=sum(int(tag(b[i],'joint','reference').startswith('false'))-int(tag(a[i],'joint','reference').startswith('false')) for i in filtered))

def compute(rows):
    ratings,totals=assigned(rows)
    report={}
    for cell,m in sorted(ratings.items()):
        items=list(m.values())
        blocks={ed:profile([x for x in items if x['editor']==ed]) for ed in models}
        eligible=[(m[p['LOCAL']],m[p['DOCUMENT']]) for p in all_pairs if {m[p[k]]['reference'] for k in ('LOCAL','DOCUMENT')}==set(DECIDED)]
        report[name(cell)]=dict(joint=profile(items),repair=profile(items,'repair','reference_repair'),
            by_editor=blocks,timed=profile(items,'joint','fresh'),
            opposing_pairs=len(eligible),opposing_sources=len({a['event'] for a,b in eligible}),
            correct_pairs=sum(a['joint']==a['reference'] and b['joint']==b['reference'] for a,b in eligible))
    pairwise=[]
    for cell in sorted(ratings):
        for d,(axis,levels) in enumerate([('family',['GLM','Qwen']),('method',['direct','structured']),('evidence',['E0','E1'])]):
            if cell[d]!=levels[0]:continue
            other=cell[:d]+(levels[1],)+cell[d+1:]
            a,b=ratings[cell],ratings[other]
            for omit in ['none']+sorted({x['event'] for x in rows}):
                keep=[x['id'] for x in rows if x['event']!=omit]
                pairwise.append(dict(factor=axis,first=name(cell),second=name(other),omit=omit,**contrast(a,b,keep)))
    assert len(pairwise)==12*25
    dump('contrasts.csv',pairwise)
    output=dict(transport=totals,cells=report)
    save('results/factorial.json',output)
    return output
