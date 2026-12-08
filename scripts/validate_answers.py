"""Verify every answer record, ID reference, source question and word budget."""
import json,pathlib,re
from model_papers import entries_for
import argparse
parser = argparse.ArgumentParser(description="Validate the generated study data")
parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[1])
r = parser.parse_args().root
catalog=json.loads((r/'data/catalog.json').read_text())
totals={'topics':0,'A':0,'B':0,'source':0,'C':0,'direct_or_related':0}
for m in catalog['subjects']:
 d=json.loads((r/m['file']).read_text());b=json.loads((r/m['answersFile']).read_text()); assert b['subject']==m['id']; ids={k:{x['id'] for x in d[k]} for k in ('topics','cases','sections','problems')}
 assert set(b['topicAnswers'])==ids['topics']; assert set(b['problemAnswers'])==ids['problems']; assert set(b['relatedProblems'])==ids['topics']
 assert len(b['questions'])==len({q['id'] for q in b['questions']})
 for tid,ans in b['topicAnswers'].items():
  assert set(ans)=={'A','B'} and all(a['topicIds']==[tid] and a['part']==k for k,a in ans.items()),tid
 expected={a['id']:a for a in entries_for(m['id'], d)}
 additions=[a for a in b['questions']+list(b['problemAnswers'].values()) if 'paperRefs' in a]
 assert expected=={a['id']:a for a in additions} and len(additions)==len(expected),m['id']
 for q in b['questions']:assert q['topic'] in ids['topics'] and q['topic'] in q['topicIds'] and (q['source'] in ('Assignment I','Assignment II','Mid-sem I','Mid-sem II') or q['id'] in expected),q
 for pid,a in b['problemAnswers'].items():
  p=next(p for p in d['problems'] if p['id']==pid); assert a['topicIds']==[p['topic']] and a['part']=='C';assert {'Facts','Issue','Applicable law','Application to the facts','Conclusion'}<={x['heading'] for x in a['blocks']},pid
 for a in [a for x in b['topicAnswers'].values() for a in x.values()]+b['questions']+list(b['problemAnswers'].values()):
  assert set(a['topicIds'])<=ids['topics'] and a['prompt'] and a['blocks'];assert a['wordCount']>0
  if a['part']=='A':assert a['wordCount']<=250,(m['id'],a['prompt'],a['wordCount'])
  if a['part']=='B':assert a['wordCount']<=530,(m['id'],a['prompt'],a['wordCount'])
  for bl in a['blocks']:
   assert bl['heading'] and any(bl.get(k) for k in ('text','cases','sections')),bl
   assert set(bl.get('cases',[]))<=ids['cases'],bl;assert set(bl.get('sections',[]))<=ids['sections'],bl
 for tid,links in b['relatedProblems'].items():
  assert set(links['direct']+links['related'])<=ids['problems'];assert not set(links['direct'])&set(links['related']);assert set(links['direct'])=={p['id'] for p in d['problems'] if p['topic']==tid}
 n=len(d['topics']);totals['topics']+=n;totals['A']+=n;totals['B']+=n;totals['source']+=len(b['questions']);totals['C']+=len(b['problemAnswers']);totals['direct_or_related']+=sum(bool(x['direct'] or x['related']) for x in b['relatedProblems'].values())
 print(m['id'],n,'short +',n,'essay;',len(b['questions']),'source questions;',len(b['problemAnswers']),'worked problems')
print('Answer bank validated:',totals)
