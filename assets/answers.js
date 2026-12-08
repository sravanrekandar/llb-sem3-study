/* Static answer reader. Content is stored in data/answers/*.json. */
'use strict';
let answerBanks={};
const answerUrl=(s,t,p)=>route('subject',s,'answer',t,p);
const questionUrl=(s,id)=>route('subject',s,'question',id);
const problemUrl=(s,id)=>route('subject',s,'problem',id);
const labelPart=p=>({A:'Short answer',B:'Essay answer',C:'Problem answer'}[p]||p);
const answerBank=s=>answerBanks[s]||{topicAnswers:{},questions:[],problemAnswers:{},relatedProblems:{}};
const modelAnswer=(s,t,p)=>answerBank(s).topicAnswers[t]?.[p];
const relatedProblemIDs=(s,t)=>answerBank(s).relatedProblems[t]||{direct:[],related:[]};
function answerLinks(s,t){return `<div class="answer-shortcuts">${link(answerUrl(s,t.id,'A'),'Part A · Short','answer-chip')}${link(answerUrl(s,t.id,'B'),'Part B · Essay','answer-chip')}${(relatedProblemIDs(s,t.id).direct.length+relatedProblemIDs(s,t.id).related.length)?link(route('subject',s,'related',t.id),'Part C · Problems','answer-chip'):''}</div>`;}
function answerQuestionCard(s,q){return `<a class="card card-link" href="${questionUrl(s,q.id)}"><div class="eyebrow">Part ${esc(q.part)} · ${esc(q.source)}</div><h3>${esc(q.prompt)}</h3><p>${esc(subject(s).title)} · ${esc(labelPart(q.part))} · ~${q.wordCount} words</p></a>`;}
function answerIndexCard(s,t,p){let a=modelAnswer(s,t.id,p);return `<a class="card card-link" href="${answerUrl(s,t.id,p)}"><div class="eyebrow">Part ${p} · ${esc(labelPart(p))} · ${esc(priority(t.priority))}</div><h3>${esc(t.title)}</h3><p>${esc(subject(s).title)} · ~${a.wordCount} words ${read(s,t.id)?' · ✓ Studied':''}</p></a>`;}
function topicAnswerPanel(s,t){let qs=answerBank(s).questions.filter(q=>q.topicIds.includes(t.id));return `<div class="section answer-hub"><h2>Read exam answers</h2><div class="answer-grid"><a class="answer-tile" href="${answerUrl(s,t.id,'A')}"><span class="eyebrow">Part A · 4 marks</span><strong>Short answer →</strong><span class="count">~${modelAnswer(s,t.id,'A')?.wordCount||0} words</span></a><a class="answer-tile" href="${answerUrl(s,t.id,'B')}"><span class="eyebrow">Part B · 15 marks</span><strong>Essay answer →</strong><span class="count">~${modelAnswer(s,t.id,'B')?.wordCount||0} words</span></a><a class="answer-tile" href="${route('subject',s,'related',t.id)}"><span class="eyebrow">Part C · 10 marks</span><strong>Related problems →</strong><span class="count">${relatedProblemIDs(s,t.id).direct.length} direct · ${relatedProblemIDs(s,t.id).related.length} related</span></a></div>${qs.length?`<h3 class="question-label">Asked in your exam papers</h3><div class="stack">${qs.map(q=>answerQuestionCard(s,q)).join('')}</div>`:''}</div>`;}
function relatedProblemPanel(s,topicIds,omit){let direct=[],related=[];for(let tid of topicIds){let x=relatedProblemIDs(s,tid);direct.push(...x.direct);related.push(...x.related);}direct=[...new Set(direct)].filter(x=>x!==omit);related=[...new Set(related)].filter(x=>x!==omit&&!direct.includes(x));return `<h2>Part C · Application practice</h2>${direct.length?`<h3>Directly on this topic</h3><div class="stack">${direct.map(id=>problemCard(s,get(s,'problems',id))).join('')}</div>`:''}${related.length?`<h3>Related doctrines</h3><p class="muted small">These problems test a connected issue; open the problem to see its precise doctrine.</p><div class="stack">${related.map(id=>problemCard(s,get(s,'problems',id))).join('')}</div>`:''}${!direct.length&&!related.length?`<div class="empty">No specific problem is indexed for this topic. It is still available as a short answer or essay. ${link(route('subject',s,'problems'),'Browse all subject problems')}</div>`:''}`;}
function relatedPage(s,t){breadcrumb([[subject(s).title,route('subject',s)],[t.title,topicUrl(s,t.id)],['Related problems',route('subject',s,'related',t.id)]]);return header('Part C',t.title,'Choose a hypothetical question and read the worked IRAC answer.')+answerLinks(s,t)+relatedProblemPanel(s,[t.id]);}
// Both the interactive reader and the HTML batch render the same exam answer blocks.
function renderAnswerBlocks(answer, {find, caseHref, provisionHref, escape, anchor}) {
  return answer.blocks.map(block => {
    const provisions = (block.sections || []).map(id => {
      const provision = find('sections', id);
      return provision ? anchor(provisionHref(id), provision.section + ' · ' + provision.title) : '';
    });
    const authorities = (block.cases || []).map(id => {
      const record = find('cases', id);
      if (!record) return '';
      const title = anchor(caseHref(id), record.title + ' (' + record.year + ')');
      const detail = block.detail
        ? `<p><strong>Facts:</strong> ${escape(record.facts)}</p><p><strong>Judgment:</strong> ${escape(record.judgment)}</p>`
        : '';
      return `<article class="answer-case"><h3>${title} <span class="count">${escape(record.court)}</span></h3>${detail}<p><strong>Ratio:</strong> ${escape(record.ratio)}</p></article>`;
    });
    const text = block.text ? `<p>${escape(block.text)}</p>` : '';
    const links = provisions.length ? `<div class="list-links">${provisions.join('')}</div>` : '';
    return `<section class="section answer-block ${block.heading === 'Conclusion' ? 'ratio' : ''}"><h2>${escape(block.heading)}</h2>${text}${links}${authorities.join('')}</section>`;
  }).join('');
}

function blocksHTML(s, answer, origin) {
  const topic = answer.topicIds[0];
  return renderAnswerBlocks(answer, {
    find: (kind, id) => get(s, kind, id),
    caseHref: id => caseUrl(s, id, topic, origin),
    provisionHref: id => secUrl(s, id, topic, origin),
    escape: esc,
    anchor: link
  });
}

if (typeof module !== 'undefined' && module.exports) module.exports = {renderAnswerBlocks};

function answerPage(s,a,origin,question=false){let t=get(s,'topics',a.topicIds[0]);let meta=subject(s);let p=a.part;let key=question?a.id:p+'-'+t.id;let compact=meta.expandedEssay?.key===key;breadcrumb([[meta.title,route('subject',s)],...(question?[['Question bank',route('subject',s,'answers',a.paperRefs?'past':'source')]]:[[t.title,topicUrl(s,t.id)]]),[labelPart(p),origin]]);let marks=a.paperRefs ? [...new Set(a.paperRefs.filter(r=>r.part===p).map(r=>r.marks))].join(' / ') : {A:4,B:15,C:10}[p];let budget=p==='A'?'Maximum 250 words':p==='B'?'Maximum 530 words':'Aim for clear application; expand as needed';let qs=answerBank(s).questions.filter(q=>q.topicIds.includes(t.id)&&q.part===p&&(!question||q.id!==a.id));return `${header('Part '+p+' · '+labelPart(p)+' · '+marks+' marks',a.prompt)}<div class="answer-meta"><span class="pill">${esc(a.source)}</span><span class="pill">~${a.wordCount} words${compact?' · compact answer':''}</span><span class="count">${esc(budget)}</span></div>${paperSources(s,a)}${audioPanel(s,key)}<div class="toolbar answer-switch">${link(topicUrl(s,t.id),'← Topic overview','action')}${link(answerUrl(s,t.id,'A'),'Short answer',p==='A'&&!question?'action selected':'action')}${link(answerUrl(s,t.id,'B'),'Essay answer',p==='B'&&!question?'action selected':'action')}${link(route('subject',s,'related',t.id),'Problems','action')}<button data-read="${esc(s+'/'+t.id)}" aria-pressed="${read(s,t.id)}">${read(s,t.id)?'✓ Studied · Undo':'Mark as studied'}</button></div>${compact?'<h2>Compact written answer</h2>':''}<div class="answer-text" id="answer-body">${blocksHTML(s,a,origin)}</div><div class="toolbar"><button id="copy-answer" type="button">${compact?'Copy compact answer':'Copy answer'}</button>${link(route('practice',s,t.id),'Recall this topic','action')}${link(route('subject',s,'answers',p),'All '+labelPart(p).toLowerCase()+'s','action')}</div><h2>Related topics and alternate answers</h2><div class="stack">${a.topicIds.map(id=>{let x=get(s,'topics',id);return `<article class="card"><h3>${link(topicUrl(s,id),x.title)}</h3>${answerLinks(s,x)}</article>`}).join('')}</div>${qs.length?`<h2>Questions from your exam papers</h2><div class="stack">${qs.map(q=>answerQuestionCard(s,q)).join('')}</div>`:''}${relatedProblemPanel(s,a.topicIds)}<p class="notice">${esc(answerBank(s).note)} ${s==='labour'||s==='company'?esc(subjects[s].note):''}</p>`;}
function fullProblemPage(s,p){let a=answerBank(s).problemAnswers[p.id];if(!a)return problemPage(s,p);let t=get(s,'topics',p.topic);let origin=problemUrl(s,p.id);breadcrumb([[subject(s).title,route('subject',s)],[t.title,topicUrl(s,t.id)],['Problem answer',origin]]);return `${header('Part C · 10 marks · IRAC',p.title)}<div class="answer-meta"><span class="pill">${esc(a.source)}</span><span class="pill">~${a.wordCount} words</span></div>${paperSources(s,a)}${answerLinks(s,t)}<div id="problem-facts-copy">${p.facts === p.title ? '' : section('Question / facts',p.facts)}</div>${audioPanel(s,'problem-'+p.id)}<details class="section answer-reveal" open><summary>Worked answer · tap to hide or reveal</summary><div class="answer-text" id="answer-body">${blocksHTML(s,{...a,blocks:a.blocks.filter(b=>b.heading!=='Facts')},origin)}</div></details><div class="toolbar"><button id="copy-answer">Copy worked answer</button>${link(topicUrl(s,t.id),'← Back to topic','action')}${link(route('subject',s,'problems'),'All subject problems','action')}</div>${relatedProblemPanel(s,[t.id],p.id)}<p class="notice">${esc(answerBank(s).note)} ${s==='labour'||s==='company'?esc(subjects[s].note):''}</p>`;}
function referenceAnswerLinks(s,topics){return `<h2>Read linked exam answers</h2><div class="stack">${topics.map(t=>`<article class="card"><h3>${link(topicUrl(s,t.id),t.title)}</h3>${answerLinks(s,t)}</article>`).join('')||'<p class="muted">No topic answers linked.</p>'}</div>`;}
function originBack(s,origin){if(!origin||!origin.startsWith('#/subject/'))return '';try{let [a,sub,type,id,part]=origin.slice(2).split('/').map(decodeURIComponent);if(a!=='subject'||sub!==s)return '';let ok=(type==='answer'&&modelAnswer(s,id,part))||(type==='question'&&answerBank(s).questions.some(q=>q.id===id))||(type==='problem'&&answerBank(s).problemAnswers[id]);return ok?`<div class="toolbar return-answer">${link(origin,'← Return to the answer you were reading','action')}</div>`:'';}catch{return '';}}
const paperPdf = 'assets/3Yrs%20LLB%20SEM-3%20Model%20Papers.pdf';

function paperCitation(ref) {
  return `${ref.year} · ${ref.batch} batch · p.${ref.page} Q${ref.number} · Part ${ref.part}, ${ref.marks} marks`;
}

function paperSources(s, answer) {
  if (!answer.paperRefs) return '';
  const refs = answer.paperRefs.map(ref => link(paperPdf + '#page=' + ref.page, paperCitation(ref)));
  return `<div class="section">${tag(answer.priority)} <strong>Previous-year appearances</strong>
    <div class="list-links">${refs.join('')}</div>
    ${link(route('subject', s, 'answers', 'past'), 'See this paper’s priority list')}</div>`;
}

function pastPaperEntries(s) {
  const bank = answerBank(s);
  const answers = [...bank.questions, ...Object.values(bank.problemAnswers)].filter(a => a.paperRefs);
  return answers.map(a => {
    const url = a.part === 'C' ? problemUrl(s, a.id) : questionUrl(s, a.id);
    const cites = a.paperRefs.map(paperCitation).join(' / ');
    const parts = [...new Set(a.paperRefs.map(r => r.part))].sort().join('');
    return {s, source: a.source, part: parts, priority: a.priority, text: a.prompt + ' ' + get(s, 'topics', a.topic).title + ' ' + cites,
      pages: new Set(a.paperRefs.map(r => r.page)).size, first: a.paperRefs[0],
      html: `<a class="card card-link" href="${esc(url)}"><div class="eyebrow">${esc(priority(a.priority))} · ${esc(subject(s).title)}</div>
        <h3>${esc(a.prompt)}</h3><p>${esc(cites)}</p></a>`};
  });
}

function paperOrder(a, b) {
  const ranks = ['must', 'important', 'backup'];
  return ranks.indexOf(a.priority) - ranks.indexOf(b.priority) || b.pages - a.pages ||
    b.first.year - a.first.year || a.first.page - b.first.page || a.first.number - b.first.number;
}

function answerIndex(s, mode='source') {
  const tabs = [['source','Internal questions'], ['past','Previous-year additions'], ['A','Short answers'], ['B','Essay answers'], ['C','Problems']];
  if (!tabs.some(([key]) => key === mode)) mode = 'source';
  const indexRoute = tab => s ? route('subject', s, 'answers', tab) : route('answers', tab);
  const past = mode === 'past';
  const meta = s ? subject(s) : null;
  breadcrumb([...(meta ? [[meta.title, route('subject', s)]] : []), ['Answer bank', indexRoute(mode)]]);
  const entries = [];
  for (const [id, d] of Object.entries(subjects)) {
    if (s && s !== id) continue;
    const bank = answerBank(id);
    if (past) entries.push(...pastPaperEntries(id));
    else if (mode === 'source') entries.push(...bank.questions.filter(q => !q.paperRefs).map(q => ({
      s:id, source:q.source, part:q.part, priority:get(id,'topics',q.topic).priority, text:q.prompt, html:answerQuestionCard(id,q)
    })));
    else if (mode === 'C') entries.push(...d.problems.map(p => ({
      s:id, source:bank.problemAnswers[p.id].source, part:'C', priority:bank.problemAnswers[p.id].priority || get(id,'topics',p.topic).priority,
      text:p.title+' '+p.facts, html:problemCard(id,p)
    })));
    else entries.push(...d.topics.map(t => ({
      s:id, source:'Generated revision question', part:mode, priority:t.priority, text:t.title+' '+t.summary, html:answerIndexCard(id,t,mode)
    })));
  }
  if (past) entries.sort(paperOrder);
  const kind = past ? 'questions added from the 2021–2025 model papers' : mode === 'source' ? 'assignment and mid-semester questions' : mode === 'C' ? 'worked problems' : 'topic-based answer drafts';
  const title = past ? 'Previous-year additions' : meta ? meta.title : 'All five papers';
  const subtitle = (past && meta ? meta.title + ' · ' : '') + entries.length + ' ' + kind;
  const partFilter = past || mode === 'source' ? `<label>Part<select id="answer-part"><option value="all">All</option><option value="A">A · Short</option><option value="B">B · Essay</option>${past ? '<option value="C">C · Problem</option>' : ''}</select></label>` : '';
  const sources = ['Assignment I','Assignment II','Mid-sem I','Mid-sem II'];
  const sourceFilter = mode === 'source' ? `<label>Source<select id="answer-source"><option value="all">All</option>${sources.map(x=>`<option>${x}</option>`).join('')}</select></label>` : '';
  return header('Exam answer library', title, subtitle) +
    `<div class="toolbar answer-switch">${tabs.map(([key,label]) => link(indexRoute(key), label, 'action' + (key === mode ? ' selected' : ''))).join('')}</div>
    ${past ? '<p class="muted">Start with repeated questions and essays from the 2022–23 admitted batch. Next come the other essays, problems and short notes from that batch. Single older-batch short notes are backup.</p>' : ''}
    <div class="filter-panel"><label>Filter by keyword<input id="answer-filter" class="filter-input" placeholder="Question, topic or subject…"></label>
    <label>Priority<select id="answer-priority"><option value="all">All</option><option value="must">Must prepare</option><option value="important">Important</option><option value="backup">Backup</option></select></label>${partFilter}${sourceFilter}</div>
    <p class="count" id="answer-count">${entries.length} shown</p><div class="stack" id="answer-results">${entries.map(x=>`<div data-answer-item data-priority="${esc(x.priority)}" data-part="${esc(x.part)}" data-source="${esc(x.source)}" data-keywords="${esc(norm(x.text+' '+subject(x.s).title))}">${x.html}</div>`).join('')}</div><p id="answer-empty" class="empty" hidden>No matching questions. Change the filters.</p>`;
}
function filterAnswers(){let q=norm($('answer-filter')?.value||''),p=$('answer-priority')?.value||'all',part=$('answer-part')?.value||'all',src=$('answer-source')?.value||'all',n=0;view.querySelectorAll('[data-answer-item]').forEach(el=>{let ok=q.split(' ').every(x=>el.dataset.keywords.includes(x))&&(p==='all'||el.dataset.priority===p)&&(part==='all'||el.dataset.part.includes(part))&&(src==='all'||el.dataset.source===src);el.hidden=!ok;if(ok)n++;});if($('answer-count'))$('answer-count').textContent=n+' shown';if($('answer-empty'))$('answer-empty').hidden=n!==0;}
async function loadAnswerBanks(){let pairs=await Promise.all(catalog.subjects.map(async s=>{let r=await fetch(s.answersFile||`data/answers/${s.id}.json`);if(!r.ok)throw Error('Could not load answer bank for '+s.title);return [s.id,await r.json()];}));answerBanks=Object.fromEntries(pairs);}
