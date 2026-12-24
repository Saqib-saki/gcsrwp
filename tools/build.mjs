// Builds one ready-to-publish app per college.
//   node tools/build.mjs          → every folder in colleges/  →  dist/<college id>/
//   node tools/build.mjs demo     → only that college
// The app itself (index.html, sw.js, manifest.json, timetable-*.js) is the master copy: improve it once, build, all colleges get it.
// The build STOPS if a college's app would still contain the master college's names, or would save data in another college's account.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'dist');
const read = (f) => fs.readFileSync(path.join(ROOT, f), 'utf8');
const fail = (m) => { throw new Error(m); };
const htmlEsc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

const master = read('index.html');
const BLOCK = /\/\*COLLEGE-START\*\/[\s\S]*?\/\*COLLEGE-END\*\//;
const M = JSON.parse(master.match(BLOCK)[0].replace(/^\/\*COLLEGE-START\*\/\s*window\.COLLEGE = /, '').replace(/;\s*\/\*COLLEGE-END\*\/$/, ''));

/* ---------- blank timetables: same functions as the master's files, none of its classes, rolls or teachers ---------- */
function setConst(src, name, value) {
  const re = new RegExp('^const ' + name + ' = [\\s\\S]*?^[\\]}].*;?$', 'm');
  if (!re.test(src)) fail('blank timetable: "' + name + '" not found');
  return src.replace(re, () => 'const ' + name + ' = ' + value + ';');
}
function cut(src, from, to) {
  const a = src.indexOf(from), b = to ? src.indexOf(to, a) : src.length;
  if (a < 0 || b < 0) fail('blank timetable: marker not found: ' + (a < 0 ? from : to));
  return src.slice(0, a) + src.slice(b);
}
const noHeader = (src) => '// Blank timetable: this college\'s classes come from its own Google Sheet.\n' + src.replace(/^(\s*\/\/.*\n)+/, '');
function blankTimetables() {
  let e1 = read('timetable-engine.js');
  e1 = setConst(e1, 'GROUP_RANGES', '[]');
  e1 = cut(e1, 'function urduBatch', 'function buildSchedule(');
  e1 = cut(e1, '\n  const rows = [];\n  const rotating = [];') + '\n  return null;\n}\n';
  e1 = e1.replace(M.ditRoom, "To be announced");
  let e2 = read('timetable-engine-2.js');
  e2 = setConst(e2, 'GROUP_RANGES_2', '[]');
  e2 = setConst(e2, 'GROUP_NAMES_2', '{}');
  e2 = e2.replace(/^\/\/ Rolls admitted.*\n/m, '').replace(/^const GROUP_EXTRA_2 = .*$/m, 'const GROUP_EXTRA_2 = [];');
  e2 = cut(e2, "  if (!roll || roll < 1 || roll > 1500) return null;") + '  return null;\n}\n';
  let six = read('timetable-67.js');
  six = cut(six, 'const ARTS_F_1', 'const SIX7');
  six = setConst(six, 'SIX7', '{ 1: [], 2: [] }');
  let star = read('timetable-star.js');
  for (const n of ['BRIGHT_STAR', 'STAR_TT', 'STAR_ROT']) star = setConst(star, n, '{ 1: [], 2: [] }'.replace(/\[\]/g, n === 'BRIGHT_STAR' ? '{}' : '[]'));
  let bs = read('timetable-bs.js');
  bs = setConst(bs, 'BS_TT', '[]');
  const out = { 'timetable-engine.js': e1, 'timetable-engine-2.js': e2, 'timetable-67.js': six, 'timetable-star.js': star, 'timetable-bs.js': bs, 'timetable-dit.js': read('timetable-dit.js').split('\n').filter((l) => /^const DIT_SLOTS/.test(l)).join('\n') + '\nconst DIT_TT = [];\n' };
  for (const f of Object.keys(out)) { out[f] = noHeader(out[f]); new Function(out[f]); }   // new Function = syntax check only
  return out;
}

/* words that must never appear in another college's app: the master's names, and every teacher in its timetables */
function masterWords() {
  const w = new Set(['GGCS', 'GCS', 'Rawalpindi', 'Satellite Town', 'Athar Qaseem', M.attendanceApi, ...M.developers.map((d) => d.replace(/^(Prof|Dr)\. /, ''))]);
  const src = fs.readdirSync(ROOT).filter((f) => /^timetable-.*\.js$/.test(f)).map(read).join('\n');
  for (const m of src.matchAll(/["'](?:Prof|Dr)\. ([^"'+]+?)["']/g)) w.add(m[1].trim());
  return [...w];
}

/* ---------- one college ---------- */
const NEED = ['shortName', 'fullName', 'principal', 'firstRecordDate', 'launchDate', 'developers'];
const ICONS = ['college-logo.png', 'icon-192.png', 'icon-512.png', 'maskable-512.png', 'apple-touch-icon.png', 'favicon-32.png'];

function build(id, blank, words) {
  const dir = path.join(ROOT, 'colleges', id);
  if (!/^[a-z0-9-]+$/.test(id) || id === M.id) fail('the folder name may only have small letters, numbers and "-", and may not be "' + M.id + '"');
  const c = JSON.parse(fs.readFileSync(path.join(dir, 'college.json'), 'utf8'));
  for (const k of NEED) if (!c[k] || !c[k].length) fail('college.json: "' + k + '" is missing');
  for (const k of ['firstRecordDate', 'launchDate']) if (!/^\d{4}-\d\d-\d\d$/.test(c[k])) fail('college.json: "' + k + '" must look like 2027-01-15');
  const api = c.attendanceApi || '';
  if (api && !/^https:\/\/script\.google\.com\/macros\/s\/[\w-]+\/exec$/.test(api)) fail('college.json: "attendanceApi" must be the Google link ending in /exec');
  if (api === M.attendanceApi) fail('attendanceApi is the MASTER college\'s link: this college\'s data would go into the wrong Google account');
  for (const f of ICONS) if (!fs.existsSync(path.join(dir, 'icons', f))) fail('icons/' + f + ' is missing (run: python3 tools/make-icons.py ' + id + ')');

  const cfg = {
    id, shortName: c.shortName, nameForMessages: c.shortName, backupName: c.shortName, fullName: c.fullName,
    principal: c.principal, principalRole: c.principalRole || 'Principal',
    principalMessage: c.principalMessage || 'Learn with purpose, teach with passion, and together let us make every day a step towards excellence.',
    developers: c.developers, ownerName: '', attendanceApi: api, firstRecordDate: c.firstRecordDate, launchDate: c.launchDate,
    periodTimes: c.periodTimes || M.periodTimes, ditRoom: c.ditRoom || 'Room to be announced',
    coverage1: c.coverage1 || 'Covers all 1st Year groups.', coverage2: c.coverage2 || 'Covers all 2nd Year groups.'
  };

  // page: settings block, then the fixed words in the page itself
  const shortDate = (iso) => new Date(iso + 'T12:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' }).replace('Sept', 'Sep');
  let html = master.replace(BLOCK, () => '/*COLLEGE-START*/\nwindow.COLLEGE = ' + JSON.stringify(cfg, null, 2).replace(/</g, '\\u003c') + ';\n/*COLLEGE-END*/');
  const at = html.indexOf('/*COLLEGE-START*/');
  let page = html.slice(0, at);
  const swap = (a, b) => { if (!page.includes(a)) fail('master page changed: "' + a + '" not found, update tools/build.mjs'); page = page.split(a).join(b); };
  swap(M.fullName, htmlEsc(c.fullName));
  swap(M.shortName, htmlEsc(c.shortName));
  swap(M.backupName, htmlEsc(c.shortName));
  swap(M.principal, htmlEsc(c.principal));
  swap('Dr. Athar Qaseem (Principal)', 'Dr. Ahmed Khan (Principal)');
  swap('Prof. Saqib Munawar', 'Prof. Ahmed Khan');
  swap('(' + shortDate(M.launchDate) + ')', '(' + shortDate(c.launchDate) + ')');
  swap(M.ditRoom, htmlEsc(cfg.ditRoom));
  html = page + html.slice(at);
  // class types this college does not have disappear from the Time Table menu
  const has = Object.assign({ brightStar: false, dit: false, bs: true }, c.classes || {});
  const hide = [];
  if (!has.brightStar) hide.push('[data-go^="/timetable/star/"]');
  if (!has.dit) hide.push('[data-go="/timetable/dit"]');
  if (!has.bs) hide.push('#ttBsToggle', '#ttBsList');
  if (hide.length) html = html.replace('</head>', '<style>' + hide.join(',') + '{display:none!important}</style>\n</head>');

  const mf = JSON.parse(read('manifest.json'));
  mf.name = mf.short_name = c.shortName;
  mf.description = c.fullName + ' — timetables, faculty workload, notices and resources for students and faculty.';

  const data = {
    collegeName: c.fullName, appName: c.shortName, updatedAt: c.updatedAt || '', patron: c.principal, patronRole: cfg.principalRole,
    faculty: {}, notices: c.notices || [], resources: c.resources || [], attendanceApi: api, noClassDays: c.noClassDays || []
  };

  const files = Object.assign({ 'index.html': html, 'manifest.json': JSON.stringify(mf, null, 2), 'data.json': JSON.stringify(data, null, 1), 'sports-plan-2026.json': '{"matches":[]}' }, blank);
  const icons = fs.readdirSync(path.join(dir, 'icons')).filter((f) => f !== 'logo.png' && /\.(png|jpg)$/.test(f));
  if (!icons.includes('hed-logo.png')) icons.push('hed-logo.png');
  let sw = read('sw.js').replace(/^\/\*[\s\S]*?\n/, '/* ' + c.shortName.replace(/\*\//g, '') + ' — service worker\n').replace("const PREFIX = 'gcs-portal-';", "const PREFIX = '" + id + "-portal-';");
  if (!sw.includes("'" + id + "-portal-'")) fail('sw.js changed: PREFIX line not found');
  // the phone's saved copy may only list files that exist
  sw = sw.replace(/^ {2}'\.\/icons\/([^']+)',?\n/gm, (l, f) => (icons.includes(f) ? l : ''));
  files['sw.js'] = sw;

  for (const [f, text] of Object.entries(files)) {
    const own = [c.fullName, c.shortName, c.principal, ...c.developers, JSON.stringify(c.resources || []), JSON.stringify(c.notices || []), String(c.principalMessage || ''), String(c.coverage1 || ''), String(c.coverage2 || '')]
      .flatMap((x) => [x, htmlEsc(x)]).filter(Boolean);
    let t = text; for (const o of own) t = t.split(o).join('');
    const hit = words.find((w) => new RegExp('(?<![A-Za-z])' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![A-Za-z])').test(t));
    if (hit) fail(f + ' still contains "' + hit + '" from the master college');
  }

  const out = path.join(OUT, id);
  fs.rmSync(out, { recursive: true, force: true });
  fs.mkdirSync(path.join(out, 'icons'), { recursive: true });
  for (const [f, text] of Object.entries(files)) fs.writeFileSync(path.join(out, f), text);
  for (const f of icons) { const own = path.join(dir, 'icons', f); fs.copyFileSync(fs.existsSync(own) ? own : path.join(ROOT, 'icons', f), path.join(out, 'icons', f)); }
  return { id, name: c.fullName, api };
}

const only = process.argv.slice(2);
const all = fs.readdirSync(path.join(ROOT, 'colleges'), { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name);
const blank = blankTimetables(), words = masterWords(), seen = {};
let bad = 0;
// two colleges must never share one Google link
for (const id of all) { try { const a = JSON.parse(fs.readFileSync(path.join(ROOT, 'colleges', id, 'college.json'), 'utf8')).attendanceApi; if (a) (seen[a] = seen[a] || []).push(id); } catch (e) { /* reported below */ } }
for (const id of only.length ? only : all) {
  try {
    const twin = Object.values(seen).find((l) => l.length > 1 && l.includes(id));
    if (twin) fail('the same Google link is used by: ' + twin.join(', '));
    const r = build(id, blank, words);
    console.log('OK    ' + id + ' — ' + r.name + (r.api ? '' : '   (no Google link yet: attendance and marks are switched off)'));
  } catch (e) { bad++; console.error('STOP  ' + id + ' — ' + e.message); }
}
if (bad) process.exit(1);
