// Called by study_content.py with a validated staging directory.
const fs = require('node:fs');
const path = require('node:path');
const {renderAnswerBlocks} = require('../assets/answers.js');
const shell = fs.readFileSync(path.join(__dirname, '../templates/exam/reading-page.html'), 'utf8');
const stage = process.argv[2];
const output = path.join(stage, 'study-html');
const read = name => JSON.parse(fs.readFileSync(path.join(stage, name), 'utf8'));
const catalog = read('data/catalog.json');
const briefs = read('briefs.json');
const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
})[c]);
const anchor = (href, title) => `<a href="${escape(href)}">${escape(title)}</a>`;
const list = links => `<ul>${links.map(link => `<li>${link}</li>`).join('')}</ul>`;
const section = (heading, text) => `<section class="section"><h2>${escape(heading)}</h2><p>${escape(text)}</p></section>`;
let count = 0;

function page(file, title, content, parent, redirectTo) {
  const directory = path.dirname(file);
  const relative = target => path.relative(directory, target).split(path.sep).join('/');
  const navigation = parent ? `<nav aria-label="Study navigation">${anchor(relative(parent.file), parent.title)}</nav>` : '';
  const redirect = redirectTo ? '<meta http-equiv="refresh" content="0;url='+escape(relative(redirectTo))+'">' : '';
  const fields = {title: escape(title), stylesheet: relative('style.css'), navigation, content, redirect};
  const html = shell.replace(/{{(title|stylesheet|navigation|content|redirect)}}/g, (_, field) => fields[field]);
  fs.mkdirSync(path.join(output, directory), {recursive: true});
  fs.writeFileSync(path.join(output, file), html);
  count++;
}

const home = {file: 'index.html', title: 'Semester III study library'};
const caseIndex = {file: 'cases/index.html', title: 'Semester case law'};
const subjects = Object.fromEntries(catalog.subjects.map(p => [p.id, read(p.file)]));
const caseFiles = new Map();
for (const [paper, subject] of Object.entries(subjects)) {
  for (const c of subject.cases) caseFiles.set(paper+'/'+c.id, 'cases/'+c.caseId+'.html');
}
function briefLink(_, paper, kind, id) {
  const target = kind === 'case' ? caseFiles.get(paper+'/'+id) : paper+'/'+kind+'/'+id+'.html';
  return 'href="../'+target+'"';
}
const caseLinks = [];
for (const [caseId, brief] of Object.entries(briefs)) {
  const [paper, localId] = Object.entries(brief.papers)[0];
  const c = subjects[paper].cases.find(record => record.id === localId);
  const title = c.title+' ('+c.year+')';
  const papers = Object.entries(brief.papers).map(([id, localId]) => {
    const label = anchor('../'+id+'/index.html', catalog.subjects.find(p => p.id === id).title);
    const record = subjects[id].cases.find(c => c.id === localId);
    return Object.keys(brief.papers).length > 1 ? label+' — '+escape(record.relevance) : label;
  });
  const content = '<p>'+escape(brief.court)+'</p><p>'+escape(brief.decision)+'</p>'+
    (papers.length > 1 ? '<details><summary>How each paper uses this case</summary>'+list(papers)+'</details>' : '<p>Studied in '+papers[0]+'</p>')+brief.html.replace(/href="#\/subject\/([a-z0-9-]+)\/(case|topic|section)\/([a-z0-9-]+)"/g, briefLink);
  page('cases/'+caseId+'.html', title, content, caseIndex);
  caseLinks.push({title, link: anchor(caseId+'.html', title)});
}
page(caseIndex.file, caseIndex.title, list(caseLinks.sort((a,b)=>a.title.localeCompare(b.title)).map(c=>c.link)), home);
page(home.file, home.title, list([anchor(caseIndex.file, caseIndex.title), ...catalog.subjects.map(p => anchor(p.id+'/index.html', p.title))]));
fs.copyFileSync(path.join(__dirname, '../assets/style.css'), path.join(output, 'style.css'));

for (const paper of catalog.subjects) {
  const subject = subjects[paper.id];
  const bank = read(paper.answersFile);
  const parent = {file: paper.id + '/index.html', title: paper.title};
  const groups = new Map();
  function add(group, file, title, body) {
    page(paper.id + '/' + file, title, body, parent);
    if (!groups.has(group)) groups.set(group, []);
    groups.get(group).push(anchor(file, title));
  }
  const context = {
    find: (kind, id) => subject[kind].find(record => record.id === id),
    caseHref: id => '../../' + caseFiles.get(paper.id+'/'+id),
    provisionHref: id => '../section/' + id + '.html', escape, anchor
  };
  function answer(group, file, record) {
    const refs = (record.paperRefs || []).map(r =>
      `${r.year} · ${r.batch} batch · p. ${r.page}, Q${r.number} · Part ${r.part}, ${r.marks} marks`);
    const source = [record.source, ...refs].map(escape).join('<br>');
    add(group, file, record.prompt, `<p>Part ${escape(record.part)} · ${source}</p>` + renderAnswerBlocks(record, context));
  }
  for (const t of subject.topics) {
    const answers = bank.topicAnswers[t.id];
    const links = ['A','B'].map(part => {
      const file = 'answer/' + t.id + '-' + part + '.html';
      answer('Part ' + part + ' topic answers', file, answers[part]);
      return anchor('../' + file, 'Part ' + part + ' answer');
    });
    for (const id of bank.relatedProblems[t.id].direct) links.push(anchor('../problem/'+id+'.html', bank.problemAnswers[id].prompt));
    for (const id of [...t.coreCases, ...t.additionalCases]) links.push(anchor(context.caseHref(id), context.find('cases', id).title));
    for (const id of t.sections) links.push(anchor(context.provisionHref(id), context.find('sections', id).title));
    add('Topics', 'topic/'+t.id+'.html', t.title, '<p>'+escape(t.summary)+'</p>'+list(links));
  }
  for (const q of bank.questions) answer('Source questions', 'question/'+q.id+'.html', q);
  for (const [id,q] of Object.entries(bank.problemAnswers)) answer('Part C problems', 'problem/'+id+'.html', q);
  for (const c of subject.cases) {
    const file = caseFiles.get(paper.id+'/'+c.id);
    const title = c.title+' ('+c.year+')';
    // Keep previously exported addresses usable when updating a reading edition in place.
    page(paper.id+'/case/'+c.id+'.html', title, '<p>'+anchor('../../'+file, 'Read the shared case brief')+'</p>', parent, file);
    if (!groups.has('Case law')) groups.set('Case law', []);
    groups.get('Case law').push(anchor('../'+file, title));
  }
  for (const p of subject.sections) add('Provisions', 'section/'+p.id+'.html', p.section+' · '+p.title, section(p.act,p.summary));
  page(parent.file, parent.title, [...groups].map(([group,links])=>'<h2>'+escape(group)+'</h2>'+list(links)).join(''), home);
}
console.log(`Generated ${count} standalone HTML pages.`);
