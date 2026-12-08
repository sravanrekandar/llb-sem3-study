"""Build the answer-bank JSON files from curated notes and the existing subject data.
No network or dependencies. Existing topic/case/section IDs are preserved.
"""
import json, pathlib, re
from model_papers import add_paper_questions, question_list
ROOT=pathlib.Path(__file__).resolve().parents[1]

def read_rows(name):
    out={}; current=None
    for line in (ROOT/'scripts'/name).read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('['): current=line[1:-1]; out[current]=[]; continue
        out[current].append(line.split('|'))
    return out

NOTES={s:{i:(a,b) for i,a,b in rows} for s,rows in read_rows('answer_notes.txt').items()}
GUIDANCE={s:{i:(a,b) for i,a,b in rows} for s,rows in read_rows('problem_guidance.txt').items()}
ALIASES=read_rows('question_aliases.txt')
EXTRA_PROBLEMS=read_rows('extra_problems.txt')
# A few internal-paper short questions have narrower or outside-syllabus wording.
# These focused notes avoid presenting the broader topic draft as a direct answer.
FOCUS={
 'Oral Transfer': ('Section 9 of the Transfer of Property Act, 1882 permits a transfer without writing whenever writing is not expressly required by law. Oral transfer is therefore not a universal method of conveyance. The requirements depend on the kind of property and transaction. Sale, gift of immovable property, specified mortgages and specified leases require the prescribed registered instrument. Mere delivery or oral agreement does not replace mandatory registration. The section recognises freedom of form only where the law permits it.', ['suraj'], ['s9','s54','s59','s107','s123']),
 'Contingent Interest': ('Under Section 21 of the Transfer of Property Act, a contingent interest is one created to take effect only on the happening or non-happening of a specified uncertain event. It becomes vested when the event happens or its happening becomes impossible, as applicable. A transfer to B if B attains a specified qualification is contingent. Unlike a vested interest under Section 19, it depends upon fulfilment of an uncertain condition, not mere postponement of possession. Section 21 also contains a special rule concerning income given to a person before attaining a specified age.', [], ['s19','s21']),
 'Condition subsequent': ('A condition subsequent is a condition attached to an interest already created, on the occurrence of which that interest may cease. It differs from a condition precedent, which must be fulfilled before an interest comes into existence. Sections 31 and 32 of the Transfer of Property Act govern specified conditions for cessation of interests; the condition must be legally valid. For example, an interest may be made to terminate on a specified lawful uncertain event. Invalid conditions cannot be used to defeat an interest in a manner prohibited by the Act.', [], ['s25']),
 'Dominant Heritage': ('Section 4 of the Indian Easements Act, 1882 defines the dominant heritage as the land for the beneficial enjoyment of which an easement exists. Its owner or occupier is the dominant owner. The land on which the liability is imposed is the servient heritage. For instance, if the owner of plot A has a lawful right of way over plot B for access to A, plot A is the dominant heritage and B the servient heritage. An easement benefits the dominant land rather than merely granting personal permission to an individual.', [], ['e4']),
 'Tenancy at Will': ('A tenancy at will is an occupation of property with the landlord’s consent for an indefinite period, continuing at the will of the parties subject to applicable law. It is distinguished from a fixed-term lease, a periodic tenancy and tenancy at sufferance. A tenant at sufferance remains after lawful possession has ended without fresh assent; holding over under Section 116 may create a new tenancy where the landlord accepts rent or otherwise assents. The court examines intention and conduct, not merely the label used. Any termination and recovery of possession must comply with applicable legal requirements.', [], ['s105','s116']),
 'Finder of Lost Goods': ('A finder of goods belonging to another who takes them into custody has the responsibilities of a bailee under Section 71 of the Indian Contract Act, 1872. The finder must take reasonable care and make reasonable efforts to identify the true owner, and cannot treat the goods as personal property. Under Section 168 the finder may retain the goods against the owner until lawful compensation for trouble and expense is received; a specifically offered reward may be claimed. Section 169 permits sale in limited circumstances, including inability to find the owner or refusal to pay lawful charges, together with the statutory conditions concerning perishable goods or charges amounting to two-thirds of value. The finder has possessory rights, not absolute ownership.', [], []),
 'Slave Labor': ('Slave labour means work extracted from persons treated as property or compelled to work without genuine freedom. Historically, labour moved from slavery and feudal dependence to wage contracts and statutory protections. Article 23 prohibits trafficking, begar and other similar forms of forced labour; Article 24 protects children against specified hazardous employment. The Bonded Labour System (Abolition) Act, 1976 addresses bonded labour. The welfare-state approach rejects coercion and seeks dignity, minimum conditions and effective remedies. Distinguish slavery and forced labour from ordinary contractual employment, which is itself subject to protective labour legislation.', ['pudr','bandhua'], ['a23','a39']),
 'Government Company': ('Section 2(45) of the Companies Act, 2013 defines a government company as a company in which not less than 51% of the paid-up share capital is held by the Central Government, one or more State Governments, or jointly by them, and includes a subsidiary of such a government company. It retains separate corporate personality and is governed by the Act, subject to special statutory provisions. Government ownership does not automatically make every debt a government debt. Audit, reporting and public accountability requirements may apply. Distinguish a government company from a statutory corporation and a departmental undertaking.', ['salomon'], ['s2','s9','s139']),
 'Quorum': ('Quorum is the minimum number of members required to be personally present for a valid general meeting, subject to Section 103 of the Companies Act, 2013 and the articles. Unless the articles require a larger number, a private company ordinarily requires two members personally present; public companies ordinarily require five, fifteen or thirty depending on membership size. Failure to achieve quorum within the prescribed period leads to the statutory adjournment or cancellation consequences. A proxy is ordinarily not counted as a member personally present merely by acting as proxy. Board meeting quorum is separately governed by Section 174.', [], ['s101','s173']),
 'Proxy': ('Section 105 of the Companies Act, 2013 permits a member entitled to attend and vote at a meeting to appoint another person as proxy, subject to statutory requirements. A proxy need not ordinarily be a member, but has no right to speak and generally votes only on a poll unless applicable law provides otherwise. The prescribed instrument and deposit requirements must be observed. A proxy is distinct from an authorised corporate representative and does not ordinarily count towards personally present member quorum. Proxy voting enables participation despite absence while preserving lawful meeting procedure.', [], ['s101']),
 'Lien on Shares (paper wording: Lie on Share)': ('A lien on shares is a right, ordinarily created by the articles, to retain or enforce security over shares for specified sums due to the company. It is distinct from forfeiture, which terminates membership rights in shares under the prescribed procedure. The company must establish that the articles confer a lien and comply with any notice and sale requirements. Whether a lien extends to fully paid shares or to particular debts depends on lawful articles and governing rules. A lien cannot be used to evade statutory capital-maintenance or transfer protections.', [], ['s49','s5']),
 'Perpetual Succession': ('Perpetual succession means that a company continues as a legal person despite changes, death, insolvency or retirement of its members. Under Section 9 of the Companies Act, 2013 registration creates a body corporate with perpetual succession. Its property, contracts and debts remain its own rather than passing automatically to changing shareholders. Membership can change by transfer or transmission without dissolving the company. The company ceases to exist only through lawful dissolution, strike-off or another statutory process. This is a consequence of separate corporate personality, not an exemption from winding-up law.', ['salomon'], ['s9','s248']),
 'Charge': ('A charge under Section 2(16) of the Companies Act, 2013 includes an interest or lien created on company property or assets or undertakings as security, and includes a mortgage. A fixed charge attaches to specified assets; a floating charge may cover a changing class of assets until crystallisation. Section 77 regulates registration of charges, with statutory consequences for non-registration against liquidators and creditors. The underlying repayment obligation is distinct from enforceability of security. Charges protect lenders while registration promotes transparency and priority certainty.', [], ['s2','s77']),
 'Share Certificate': ('Section 46 of the Companies Act, 2013 treats a share certificate issued under the prescribed procedure as prima facie evidence of title to the shares. It identifies the shareholder and shares held and facilitates proof of membership or transfer. Depository records govern securities held in dematerialised form. The certificate is not a conveyance of the company’s assets and does not by itself validate an unlawful or forged issue. Issue, duplicate certificates and transfer must comply with the Act and rules. Shareholders own shares, while company property belongs to the separate corporate entity.', ['macaura'], ['s43','s56']),
 'Lokpal': ('The Lokpal is an independent statutory anti-corruption institution established under the Lokpal and Lokayuktas Act, 2013. It receives complaints concerning specified public functionaries and exercises jurisdiction through preliminary inquiry, investigation and related statutory mechanisms. Its composition, appointment, tenure and powers are governed by the Act. It coordinates with appropriate investigative agencies subject to law; a complaint does not itself establish guilt. Lokayuktas operate under the relevant State legislation. The institution strengthens accountability but does not replace criminal courts or departmental remedies.', ['common17','vineet'], ['lokpal2013']),
 'Ombudsmen': ('An ombudsman is an independent institution that investigates complaints of maladministration, unfairness, delay or abuse of administrative authority. The institution developed as a mechanism of non-judicial accountability, often reporting findings and recommendations rather than issuing ordinary court judgments. India uses statutory models including Lokpal and State Lokayuktas, principally concerned with corruption within their defined jurisdiction. Powers, appointment and remedies vary by statute. An ombudsman supplements internal grievances, legislative scrutiny and judicial review and should preserve independence and procedural fairness.', ['vineet'], ['lokpal2013','cvc2003']),
 'Construction (Administrative Law paper)': ('Construction means determining the legal effect and scope of statutory language in context. In administrative law, construction of the enabling Act determines the authority’s jurisdiction, delegated legislative power, procedural obligations and limits on discretion. Interpretation identifies meaning; construction applies it to the legal issue, though the terms overlap. Courts read the statute as a whole and prefer a construction consistent with constitutional limits. An authority cannot expand its power by an interpretation inconsistent with the parent Act. This question overlaps with Interpretation of Statutes and should be revised there as well.', ['indianexpress'], ['art245','art226']),
 'Common Law (Administrative Law paper)': ('Common law refers to legal principles developed through judicial decisions rather than solely through legislation. Administrative law draws on common-law principles such as natural justice, reasonableness, fairness, the rule against bias and judicial control of public power. In India these principles operate within the Constitution and statutes; binding judicial precedent and enacted law determine their application. Common law may supplement statutory procedure where law permits, but cannot override clear legislation or constitutional provisions. The principles of natural justice illustrate how judicially developed rules constrain administrative action.', ['kraipak'], ['art14','art226']),
 'Statute': ('A statute is a law enacted by a competent legislature in accordance with constitutional procedure. It may be public or private, substantive or procedural, codifying, consolidating, amending, remedial or penal. Statutes differ from judge-made common law and subordinate legislation made under delegated authority. Their binding force depends on legislative competence, constitutional validity, commencement and applicability. Interpretation determines meaning through text, definitions, context, purpose and recognised interpretive principles. A statute must be read as a whole, with amendments and saving provisions where relevant.', [], ['a13','a245','g6']),
}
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

def wc(text): return len(re.findall(r'\S+',text))
def block(h,text=None,case_ids=None,section_ids=None,detail=False):
    r={'heading':h}
    if text:r['text']=text
    if case_ids:r['cases']=case_ids;r['detail']=detail
    if section_ids:r['sections']=section_ids
    return r

def uniq(items): return list(dict.fromkeys(items))
def case_cost(c,detail):return wc(c['title']+' '+str(c['year'])+' '+c['court']+' '+c['ratio']+(' '+c['facts']+' '+c['judgment'] if detail else ''))+5

def count_blocks(blocks,cs,ss):
    return sum(wc(b['heading'])+wc(b.get('text',''))+sum(case_cost(cs[c],b.get('detail',False)) for c in b.get('cases',[]))+sum(wc(ss[i]['section']+' '+ss[i]['title']) for i in b.get('sections',[])) for b in blocks)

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
for s,notes in NOTES.items():
    d=json.loads((ROOT/'data'/'subjects'/f'{s}.json').read_text())
    topics_by_id={t['id']:t for t in d['topics']};cs={c['id']:c for c in d['cases']};ss={p['id']:p for p in d['sections']}
    # Preserve original records; append or regenerate only explicitly named supplementary entries.
    extra_ids={r[0] for r in EXTRA_PROBLEMS.get(s,[])}
    d['problems']=[p for p in d['problems'] if p['id'] not in extra_ids and not p['id'].startswith('pyq-')]
    for pid,tid,title,facts,sec,cid,app,conclusion in EXTRA_PROBLEMS.get(s,[]):
        assert tid in topics_by_id and sec in ss and (not cid or cid in cs),(s,pid)
        d['problems'].append({'id':pid,'title':title,'facts':facts,'topic':tid,'section':sec,'case':cid or None,'analysis':app+' '+conclusion,'source':'Supplementary practice problem'})
        GUIDANCE[s][pid]=(app,conclusion)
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
        blocks=[block('Facts',p['facts']),block('Issue','Whether the stated facts satisfy the legal requirements of '+t['title']+' and what legal consequence follows.'),block('Applicable law',a,section_ids=sections),block('Case laws',case_ids=case_ids,detail=True),block('Application to the facts',app),block('Conclusion',conclusion)]
        blocks=[b for b in blocks if b.get('text') or b.get('cases') or b.get('sections')]
        problem_answers[pid]={'part':'C','prompt':p['title'],'source':'Mid-semester problem (paraphrased)' if pid in MID_IDS[s] else 'Supplementary practice problem','topicIds':[t['id']],'blocks':blocks,'wordCount':count_blocks(blocks,cs,ss),'kind':'IRAC model answer'}
    result={'schemaVersion':1,'subject':s,'note':'Compact model answers supplement the AU questions and existing revision data. Not official answer keys or individually verified legal opinions. Word counts are approximate; linked provisions may be contextual. Historical labour-law and company-law procedures are identified in the subject notes. Source questions are lightly edited for readability.','topicAnswers':topic_answers,'questions':questions,'problemAnswers':problem_answers,'relatedProblems':related}
    add_paper_questions(d, result, CLUSTERS[s])
    subjects[s] = d
    banks[s] = result
    print(s,len(topic_answers)*2,len(questions),len(problem_answers),'max A',max(a['A']['wordCount'] for a in topic_answers.values()),'max B',max(a['B']['wordCount'] for a in topic_answers.values()),'max source',max(q['wordCount'] for q in questions))

metadata = json.loads((ROOT / 'data/catalog.json').read_text())['subjects']
index = question_list(metadata, banks)
for meta in metadata:
    sid = meta['id']
    for path, records in [(meta['file'], subjects[sid]), (meta['answersFile'], banks[sid])]:
        (ROOT / path).write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
(ROOT / 'PREVIOUS_YEAR_QUESTIONS.md').write_text(index, encoding='utf-8')
