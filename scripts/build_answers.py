"""Build the answer-bank JSON files from curated notes and the existing subject data.
No network or dependencies. Existing topic/case/section IDs are preserved.
"""
import argparse, json, pathlib, re
from written_sources import apply_reference_sources, focused_questions, notes as read_notes, supplementary
from answer_words import wc, count_blocks, case_cost
from model_papers import add_paper_questions, question_list
ROOT=pathlib.Path(__file__).resolve().parents[1]

def read_rows(name):
    out={}; current=None
    for line in (ROOT/'scripts'/name).read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('['): current=line[1:-1]; out[current]=[]; continue
        out[current].append(line.split('|'))
    return out

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=pathlib.Path, default=ROOT, help="Destination for generated files")
destination = parser.parse_args().output
metadata = json.loads((ROOT / 'data/catalog.json').read_text())['subjects']
NOTES = {}
GUIDANCE = {p['id']: read_notes(p['id'], 'problems.md', ['Application', 'Conclusion']) for p in metadata}
ALIASES=read_rows('question_aliases.txt')
EXTRA_PROBLEMS = {p['id']: supplementary(p['id']) for p in metadata}
FOCUS = focused_questions()
ALIASES['property'].append(['Mid-sem II','A','property-types','','Finder of Lost Goods'])
ALIASES['administrative'] += [['Mid-sem II','A','nature','','Construction (Administrative Law paper)'],['Mid-sem II','A','nature','','Common Law (Administrative Law paper)']]
# Specific issue-focused links between related problems and topics. Do not equate
# every shared article or definition with a relevant problem.
CLUSTERS={
 'property': [['transfer','property-types','sale','buyer-seller','part-performance'],['nontransfer','feeding','ostensible','covenants','fraud'],['unborn','perpetuity','vested','conditions'],['mortgage','conditional-sale','redemption','mortgagee','marshalling','subrogation','charge'],['lease','lessor-lessee','determination','tenancies','licence'],['easement','necessity','prescription','extinction','licence'],['gift','revocation','onerous','mortis','election']],
 'labour': [['union','registration','rights','amalgamation','recognition','bargaining','unfair'],['negotiation','strike','lockout','goslow'],['industry','dispute','workman','machinery','reference','award'],['layoff','retrenchment','closure'],['standing','misconduct','enquiry','tribunal-powers','protected','unfair'],['welfare','ilo','unorganised','union','code']],
 'company': [['company','personality','veil','forms','foreign'],['moa','aoa','compare','ultra','notice','indoor','borrow'],['promoters','preinc','prospectus','allotment'],['shares','transfer','calls','premium','capital','allotment'],['directors','managerial','majority','oppression','meetings','capital'],['winding','liquidator','unregistered','debentures','borrow']],
 'administrative': [['natural','bias','hearing','exceptions','reasons','quasijudicial','civil','tribunal'],['delegation','excessive','ultra','control','subdelegation','laying','directions'],['review','discretion','malafide','proportion','wednesbury-topic','rulelaw','publicpolicy'],['certiorari','prohibition','mandamus','quo','review','alternative','remedies','tribunal'],['tort','contract','accountability','maladministration','corporations','remedies'],['expectation','estoppel','directions','discretion'],['civil','pleasure','bureaucracy','exceptions'],['nature','constitutional','separation','rulelaw','delegation'],['habeas','review','remedies','pil']],
 'interpretation': [['intro','literal','golden','mischief','purposive','internal','external','prevent','casus'],['harmonious','special','golden','prevent'],['penal','mensrea','punishment','fiscal'],['ejusdem','noscitur','literal','purposive'],['mandatory','waiver','jurisdiction'],['retrospective','repeal','commonlaw','codifying'],['constitutional','pith','residuary','repugnancy','amendment','territorial'],['activism','restraint','constitutional','stare','jurisdiction']]
}
MID_IDS={'property':{'owner','elect','conditional','merger'},'labour':{'union-form','slow','dismiss','exploitation'},'company':{'majority-debt','veil-prob','pre-contract','call-prob'},'administrative':{'tax','unguided','professor','tribunal-hearing'},'interpretation':{'vehicle','selfdefence','safeguards','time'}}

def block(h,text=None,case_ids=None,section_ids=None,detail=False):
    r={'heading':h}
    if text:r['text']=text
    if case_ids:r['cases']=case_ids;r['detail']=detail
    if section_ids:r['sections']=section_ids
    return r

def uniq(items): return list(dict.fromkeys(items))
def choose_cases(candidates,blocks,cs,ss,limit,maximum,detail):
    n=count_blocks(blocks,cs,ss);chosen=[]
    for i in uniq(candidates):
        if len(chosen)>=maximum:break
        cost=case_cost(cs[i],detail)
        if n+cost+3<=limit: chosen.append(i);n+=cost
    return chosen

def answer(t,s,part,cs,ss,extra=(),override=None,source='Generated revision question',prompt=None):
    ids=uniq([t['id'],*extra]); primary=t['id']; a,b=NOTES[s][primary]; alltopics=topics_by_id
    if override:
        text,ci,si=override
        blocks=[block('Answer',text)]
        if si:blocks.append(block('Statutory foundation',section_ids=si))
        candidates=[i for i in ci if i in cs]
    elif part=='A':
        blocks=[block('Meaning and essentials',a),block('Legal rule and limitations',b)]
        if t['sections']:blocks.insert(1,block('Statutory foundation / related provisions',section_ids=t['sections'][:3]))
        candidates=t['coreCases']+t['additionalCases']
    else:
        blocks=[block('Introduction and legal principles',a),block('Statutory foundation / related provisions',section_ids=uniq([*t['sections'],*[i for x in extra for i in alltopics[x]['sections']]])[:8]),block('Scope, exceptions and application',b)]
        for x in extra:
            aa,bb=NOTES[s][x];topic=alltopics[x]
            blocks.append(block(topic['title'],aa if len(extra)>1 else aa+' '+bb))
        candidates=uniq([*t['coreCases'],*[c for x in extra for c in alltopics[x]['coreCases']],*t['additionalCases']])
    # Remove empty statutory blocks and constrain model answers to the user's page budgets.
    blocks=[bl for bl in blocks if any(bl.get(k) for k in ('text','sections','cases'))]
    limit=250 if part=='A' else 530
    # For broad composite questions, trim by complete sentences, preserving one focused paragraph per topic.
    if part=='B' and extra:
        while count_blocks(blocks,cs,ss)>limit-55:
            eligible=[bl for bl in blocks if wc(bl.get('text',''))>42 and len(re.split(r'(?<=[.!?])\s+',bl['text']))>1]
            if not eligible:break
            bl=max(eligible,key=lambda z:wc(z['text']));bl['text']=' '.join(re.split(r'(?<=[.!?])\s+',bl['text'])[:-1])
    chosen=choose_cases(candidates,blocks,cs,ss,limit,2 if part=='A' else 4,part=='B')
    if chosen:blocks.append(block('Case laws',case_ids=chosen,detail=part=='B'))
    # Case ratios are substantive closing authorities; move final limits paragraph after cases for short answers.
    if not override:
        last=next((bl for bl in blocks if bl['heading'] in ('Legal rule and limitations','Scope, exceptions and application')),None)
        if last:
            sentences=re.split(r'(?<=[.!?])\s+(?=[A-Z])',last['text'])
            if len(sentences)>1:
                last['text']=' '.join(sentences[:-1]);blocks.append(block('Conclusion',sentences[-1]))
            else:
                blocks.remove(last);last['heading']='Conclusion and limitations';blocks.append(last)
    return {'part':part,'prompt':prompt or (('Write a short note on ' if part=='A' else 'Explain ')+t['title']+'.'),'blocks':blocks,'wordCount':count_blocks(blocks,cs,ss),'source':source,'topicIds':ids,'kind':'compact model answer'}

subjects = {}
banks = {}
for paper in metadata:
    s = paper["id"]
    d=json.loads((ROOT/'data'/'subjects'/f'{s}.json').read_text())
    notes = NOTES[s] = apply_reference_sources(d)
    topics_by_id={t['id']:t for t in d['topics']};cs={c['id']:c for c in d['cases']};ss={p['id']:p for p in d['sections']}
    # Preserve original records; append or regenerate only explicitly named supplementary entries.
    extra_ids={r[0] for r in EXTRA_PROBLEMS.get(s,[])}
    d['problems']=[p for p in d['problems'] if p['id'] not in extra_ids and not p['id'].startswith('pyq-')]
    problem_issues = {}
    for pid,tid,title,facts,sec,cid,issue,app,conclusion in EXTRA_PROBLEMS.get(s,[]):
        assert tid in topics_by_id and sec in ss and (not cid or cid in cs),(s,pid)
        d['problems'].append({'id':pid,'title':title,'facts':facts,'topic':tid,'section':sec,'case':cid or None,'analysis':app+' '+conclusion,'source':'Supplementary practice problem'})
        GUIDANCE[s][pid]=(app,conclusion)
        if issue:
            problem_issues[pid] = issue
    ps={p['id']:p for p in d['problems']}
    assert set(notes)==set(topics_by_id),(s,'notes mismatch')
    assert set(GUIDANCE[s])==set(ps),(s,'problem mismatch')
    topic_answers={};questions=[];problem_answers={};related={}
    for tid,t in topics_by_id.items():
        topic_answers[tid]={p:answer(t,s,p,cs,ss) for p in ('A','B')}
        direct=[p['id'] for p in d['problems'] if p['topic']==tid]
        other_topics=set().union(*(set(g) for g in CLUSTERS[s] if tid in g))-{tid}
        related[tid]={'direct':direct,'related':[p['id'] for p in d['problems'] if p['topic'] in other_topics]}
    for n,(src,part,tid,extra,prompt) in enumerate(ALIASES[s],1):
        t=topics_by_id[tid];others=[x for x in extra.split(',') if x]
        q=answer(t,s,part,cs,ss,others,FOCUS.get(prompt) if not (prompt=='Charge' and s=='property') else None,src,prompt);q['id']=f'q{n:02d}';q['topic']=tid;questions.append(q)
    for pid,p in ps.items():
        t=topics_by_id[p['topic']];a,b=notes[t['id']];app,conclusion=GUIDANCE[s][pid];case_ids=uniq([c for c in [p['case'],*t['coreCases']] if c])[:2];sections=uniq([p['section'],*t['sections']]);
        blocks=[block('Facts',p['facts']),block('Issue',problem_issues.get(pid, 'Whether the stated facts satisfy the legal requirements of '+t['title']+' and what legal consequence follows.')),block('Applicable law',a,section_ids=sections),block('Case laws',case_ids=case_ids,detail=True),block('Application to the facts',app),block('Conclusion',conclusion)]
        blocks=[b for b in blocks if b.get('text') or b.get('cases') or b.get('sections')]
        problem_answers[pid]={'part':'C','prompt':p['title'],'source':'Mid-semester problem (paraphrased)' if pid in MID_IDS[s] else 'Supplementary practice problem','topicIds':[t['id']],'blocks':blocks,'wordCount':count_blocks(blocks,cs,ss),'kind':'IRAC model answer'}
    result={'schemaVersion':1,'subject':s,'note':'Compact model answers supplement the AU questions and existing revision data. Not official answer keys or individually verified legal opinions. Word counts are approximate; linked provisions may be contextual. Historical labour-law and company-law procedures are identified in the subject notes. Source questions are lightly edited for readability.','topicAnswers':topic_answers,'questions':questions,'problemAnswers':problem_answers,'relatedProblems':related}
    add_paper_questions(d, result, CLUSTERS[s])
    subjects[s] = d
    banks[s] = result
    print(s,len(topic_answers)*2,len(questions),len(problem_answers),'max A',max(a['A']['wordCount'] for a in topic_answers.values()),'max B',max(a['B']['wordCount'] for a in topic_answers.values()),'max source',max(q['wordCount'] for q in questions))

index = question_list(metadata, banks)
for meta in metadata:
    sid = meta['id']
    for path, records in [(meta['file'], subjects[sid]), (meta['answersFile'], banks[sid])]:
        (destination / path).parent.mkdir(parents=True, exist_ok=True)
        (destination / path).write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(destination / 'PREVIOUS_YEAR_QUESTIONS.md').write_text(index, encoding='utf-8')
