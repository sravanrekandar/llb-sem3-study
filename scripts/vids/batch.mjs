/** One Google Vids project per scheduled request. Reconcile the same project after interruption. */
import fs from 'node:fs'
import path from 'node:path'
import {createHash, randomUUID} from 'node:crypto'
import {createRequire} from 'node:module'
import {fileURLToPath, pathToFileURL} from 'node:url'
import {execFileSync} from 'node:child_process'
import {setTimeout as sleep} from 'node:timers/promises'

const [dir, workshop, profile, action, python, stateDir] = process.argv.slice(2)
const job = JSON.parse(fs.readFileSync(path.join(dir, 'job.json')))
const skill = path.join(workshop, '.agents/skills/vids-voiceovers')
const require = createRequire(path.join(skill, 'package.json'))
const {chromium} = require('playwright-core')
const {ui} = await import(pathToFileURL(path.join(skill, 'scripts/editor.mjs')))
const {until} = await import(pathToFileURL(path.join(skill, 'scripts/browser.mjs')))
const editorial = path.join(workshop, '.agents/skills/vids-editorial/scripts/editor.mjs')
const {editorialUI} = await import(pathToFileURL(editorial))
const controller = fileURLToPath(new URL('../vids_queue.py', import.meta.url))
const get = name => JSON.parse(fs.readFileSync(path.join(dir, name), 'utf8'))
const exists = name => fs.existsSync(path.join(dir, name))
function save(name, value) {
  const tmp = path.join(dir, '.' + randomUUID())
  fs.writeFileSync(tmp, JSON.stringify(value, null, 2) + '\n', {mode: 0o600})
  fs.renameSync(tmp, path.join(dir, name))
}

async function run(page) {
  let url
  if (exists('project.json')) {
    url = get('project.json').url
    await page.goto(url, {waitUntil: 'domcontentloaded', timeout: 90000})
  } else {
    if (action === 'reconcile') throw Error('Missing project URL for an outstanding request')
    await page.goto('https://docs.google.com/videos/create', {waitUntil: 'domcontentloaded', timeout: 90000})
    await page.waitForURL(/videos\/d\/[\w-]+\/edit/, {timeout: 90000})
    url = page.url().split(/[?#]/)[0]
    save('project.json', {url})
  }
  await page.locator('#docs-file-menu').waitFor({timeout: 90000})
  const call = (op, args={}) => page.evaluate(ui, {url, op, ...args})
  async function allScenes() {
    await call('open')
    await until(() => call('ready'), 'Voiceover sidebar unavailable')
    await call('all')
  }
  async function readScene(number) {
    await call('scene', {number})
    const scene = await until(async () => {
      const s = await call('current')
      return s?.number === number && s.id && s
    }, 'Scene ID changed')
    await call('edit', scene)
    return {...scene, text: await call('copy', scene)}
  }
  async function prepare() {
    const title = page.locator('input.docs-title-input')
    await title.fill(job.title)
    await title.press('Enter')
    const add = page.locator('[aria-label^="New scene"]:visible').first()
    await add.waitFor()
    const blank = page.getByText('Blank vid', {exact: true})
    if (await blank.isVisible()) await blank.click()
    const count = await page.locator('[aria-label^="Scene "][aria-label*=" of "]').count()
    if (count < 1 || count > job.items.length) throw Error('Unexpected scene count')
    for (let n=count; n<job.items.length; n++) await add.click()
    await allScenes()
    await until(async () => (await call('cards')).length === job.items.length, 'Scene count mismatch')
    const scenes = []
    for (let i=0; i<job.items.length; i++) {
      scenes.push(await readScene(i+1))
      await call('all')
    }
    if (!exists('original.json')) {
      if (scenes.some(s => s.text.trim())) throw Error('Unexpected narration in a new project')
      save('original.json', {url, scenes})
    }
    const original = get('original.json')
    if (original.url !== url || scenes.length !== original.scenes.length ||
        scenes.some((s,i) => s.id !== original.scenes[i].id)) throw Error('Original scene identities changed')
    const enhanced = []
    fs.mkdirSync(path.join(dir,'ssml'), {recursive:true})
    for (const [i, item] of job.items.entries()) {
      const scene = scenes[i]
      const file = 'ssml/' + String(i+1).padStart(3, '0') + '.ssml'
      fs.writeFileSync(path.join(dir, file), item.ssml)
      enhanced.push({number: i+1, id: scene.id, text: item.text, ssml: file,
        originalSha256: createHash('sha256').update(original.scenes[i].text).digest('hex')})
      if (scene.text.trim() === item.text) continue
      if (scene.text !== original.scenes[i].text) throw Error('Unexpected existing narration')
      const fresh = await readScene(i+1)
      await call('paste', {...fresh, expected: fresh.text, text: item.text})
      await call('all')
    }
    save('enhanced.json', {url, voice: job.voice, scenes: enhanced})
    fs.writeFileSync(path.join(dir,'transcripts.txt'), enhanced.map((s,i) =>
      'Scene ' + s.number + '\nOriginal\n' + original.scenes[i].text + '\nVids script\n' + s.text).join('\n\n'))
    for (const [i, item] of job.items.entries()) {
      const s = await readScene(i+1)
      if (s.id !== scenes[i].id || s.text.trim() !== item.text) throw Error('Live script readback mismatch')
      await call('all')
    }
    await until(() => call('saved'), 'Drive save was not confirmed', 60000)
    if (await call('voice') !== job.voice) {
      await call('change')
      await until(async () => (await call('voices')).includes(job.voice), 'Voice unavailable')
      await call('pick', {voice: job.voice})
      await call('select', {voice: job.voice})
      await until(async () => await call('voice') === job.voice, 'Voice selection did not persist')
    }
    const state = await call('status')
    const actions = state.actions.filter(a => /^(Insert|Generate|Update) all voiceovers$/.test(a))
    if (actions.length !== 1 || state.dialogs.length || state.generating || state.tracks.length)
      throw Error('Editor not ready for a fresh request')
    // This atomic permit is irreversible. Every subsequent invocation only reconciles this project.
    execFileSync(python, [controller, '_permit', '--work-dir', stateDir, '--batch-id', job.id], {stdio:'inherit'})
    save('request.json', {url, voice: job.voice, items: job.items.map(x => x.digest), at: new Date().toISOString()})
    await call('batch', {voice:job.voice, button:actions[0]})
  }
  async function inspect() {
    const count = job.items.length
    let reported = exists('warning.json') ? get('warning.json').reported : []
    const deadline = Date.now() + 180000
    while (Date.now() < deadline) {
      const state = await call('status')
      for (const dialog of state.dialogs) {
        if (/Generate anyway/.test(dialog) && /unsupported language|remove filler text|won’t generate/.test(dialog)) {
          if (/unsupported language/.test(dialog)) {
            reported = [...new Set([...reported, ...[...dialog.matchAll(/Scenes? ([\d, and]+)/gi)]
              .flatMap(m => m[1].match(/\d+/g) || []).map(Number)])]
            save('warning.json', {dialog, reported})
          }
          await page.getByRole('button', {name:'Generate anyway'}).click()
        } else if (/Replace/.test(dialog)) await call('replace')
        else throw Error('Unrecognized editor confirmation: ' + dialog)
      }
      const confirms = []
      for (const track of state.tracks) {
        const match = / - (.+?) starting in scene (\d+) at /.exec(track)
        if (!match || match[1] !== job.voice) throw Error('Unexpected voice track')
        confirms.push(Number(match[2]))
      }
      if (new Set(confirms).size !== confirms.length || confirms.some(n => n<1 || n>count))
        throw Error('Duplicate or out-of-range voice track')
      const rejected = job.items.map((_, i) => i+1).filter(n => !confirms.includes(n))
      const message = state.messages.join(' ')
      if (!exists('dispatch-ack.json') && !state.dialogs.length &&
          (state.generating || confirms.length || /could not generate a voiceover/i.test(message))) {
        execFileSync(python,[controller,'_ack','--work-dir',stateDir,'--batch-id',job.id],{stdio:'inherit'})
        save('dispatch-ack.json',{at:new Date().toISOString(),observedGenerating:state.generating})
      }
      const explicit = /All scenes could not generate a voiceover/i.test(message) ? rejected :
        (message.match(/Scenes? ([\d, and]+) could not generate a voiceover/i)?.[1].match(/\d+/g) || []).map(Number)
      if (!state.generating && !state.dialogs.length &&
          rejected.every(n => [...reported,...explicit].includes(n)) &&
          (confirms.length === count || explicit.length || (confirms.length && reported.length)) &&
          await call('saved')) {
        const result = {url, voice:job.voice, confirmed:confirms, rejected, tracks:state.tracks, message}
        save('tracks.json',result)
        return result
      }
      await sleep(1500)
    }
    throw Error('Generation outcome pending. Resume this batch to reconcile the same project.')
  }
  if (!exists('tracks.json')) {
    if (action !== 'reconcile') await prepare()
    await allScenes()
    await inspect()
  }
  const tracks = get('tracks.json')
  if (!tracks.confirmed.length || exists('mix.mp4')) return
  if (!exists('timing.json')) {
    const timing = await page.evaluate(editorialUI, {url, op:'snapshot'})
    await allScenes()
    for (const s of timing.scenes) {
      await call('scene', {number:s.number})
      if ((await call('current'))?.id !== s.id) throw Error('Timeline scene ID mismatch')
      const tc = await page.locator('.appsFlixTimelinePlayControlsTimeCurrent').innerText()
      const [minutes,seconds] = tc.split(':').map(Number)
      s.start = minutes*60 + seconds
      await call('all')
    }
    save('timing.json', timing)
  }
  await page.locator('#docs-file-menu').click()
  await page.getByRole('menuitem', {name:/^Download/i}).hover()
  const [download] = await Promise.all([
    page.waitForEvent('download', {timeout:420000}),
    page.getByRole('menuitem',{name:/MP4 video/}).click()
  ])
  const tmp = path.join(dir,'export.partial')
  await download.saveAs(tmp)
  const fd = fs.openSync(tmp,'r'), header = Buffer.alloc(12)
  try {fs.readSync(fd,header,0,12,0)} finally {fs.closeSync(fd)}
  if (header.toString('ascii',4,8)!=='ftyp') throw Error('Download is not an MP4')
  fs.renameSync(tmp,path.join(dir,'mix.mp4'))
}

const context = await chromium.launchPersistentContext(profile, {channel:'chrome',headless:true,
  chromiumSandbox:true, acceptDownloads:true, viewport:{width:1440,height:900},
  ignoreDefaultArgs:['--use-mock-keychain','--password-store=basic']})
try {await run(context.pages()[0] || await context.newPage())} finally {await context.close()}
