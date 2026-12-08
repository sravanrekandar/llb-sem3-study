import json,re,pathlib
import argparse
parser = argparse.ArgumentParser(description="Validate the generated study data")
parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[1])
root = parser.parse_args().root
cat=json.loads((root/'data/catalog.json').read_text())
priorities={p['id'] for p in cat['priorities']}; subjects=set()
for m in cat['subjects']:
 s=json.loads((root/m['file']).read_text()); assert s['id']==m['id'] and s['id'] not in subjects; subjects.add(s['id']); ids={}
 for key in ('topics','cases','sections','problems'):
  records=s.get(key,[]); ids[key]={x['id'] for x in records}; assert len(ids[key])==len(records), (s['id'],key,'duplicate'); assert all(re.fullmatch('[a-z0-9-]+',x) for x in ids[key]);
 for t in s.get('topics',[]):
  assert t['priority'] in priorities and set(t['parts'])<=set('ABC'), t['id']; assert set(t['sections'])<=ids['sections'],t['id']; assert set(t['coreCases']+t['additionalCases'])<=ids['cases'],t['id']; assert not set(t['coreCases'])&set(t['additionalCases']),t['id']
 for c in s.get('cases',[]):
  assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',c['caseId']), c['id']; assert all(c.get(k) for k in ('title','year','court','facts','foundation','judgment','ratio','relevance','otherDescription','verification','sourceQuery')),c['id']; assert set(c['relatedSections'])<=ids['sections'],c['id']
 for p in s.get('problems',[]):
  assert p['topic'] in ids['topics'] and (p['case'] is None or p['case'] in ids['cases']) and (p['section'] in ids['sections'] or (p['section'] is None and p.get('source')=='Previous-year paper')),p['id']
 print(s['id'],{k:len(v) for k,v in ids.items()})
print('Data validation passed.')
