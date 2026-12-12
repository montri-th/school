/**
 * Students over time (time-series plan TS-10): the two trend files and the views that read them.
 *   files   citymeter-trend/1 · every district of the area index · districts add up to the province and provinces to the
 *           country in every year · a year without a school row is no_data (null), never 0 · the plan's acceptance
 *   views   the OBEC line over ten years by default with the province beside it, every affiliation from 2565 as a line
 *           of its own, no source line of the module (the view's one provenance line names the file), no caveat
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import {load, readJSON} from './helpers.js';
import {renderOverview, renderArea, provenance} from '../js/panel.js';
import {buildOverview, buildAreaProfile, stationsOf} from '../js/profile-model.js';
import {summarizeAreaInsight, filterAreaRows} from '../js/area-insight.js';
import {summarize, unitWords, provinceByCode} from '../js/model.js';
import {areaWord} from '../js/areas.js';
import {TREND_FILES, trendAt, trendBlocks, trendSource, validTrend, defaultChip} from '../js/trend-view.js';
import {direction, directionLabel, TREND_SCHEMA} from '../js/shell/trend.js';

const text = html => html.replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/\s+/g, ' ');
const obec = readJSON(TREND_FILES.obec), all = readJSON(TREND_FILES.all);
const docs = {obec, all};

function nameOf(at, lang = 'th') {
  const {index} = load();
  if (at === 'TH') return lang === 'en' ? 'Thailand' : 'ประเทศไทย';
  const [code, , district] = at.split('/');
  if (!district) { const p = provinceByCode(code); return (lang === 'en' ? p?.en : p?.th) || code; }
  const a = index.byId.get(district);
  return lang === 'en' && a.nameEn ? a.nameEn : `${areaWord(a.province)}${a.name}`;
}

test('the files: the contract, one row per area of the index, OBEC 2007–2026 and every affiliation 2022–2026', () => {
  const {indexJSON} = load();
  assert.ok(validTrend(obec, 'students-obec') && validTrend(all, 'students-all'));
  assert.equal(obec.schema, TREND_SCHEMA);
  assert.deepEqual([obec.time.start, obec.time.end, all.time.start, all.time.end], ['2007', '2026', '2022', '2026']);
  assert.equal(obec.segments.length, 1, 'one definition for twenty years');
  assert.equal(all.segments.length, 1);
  const districts = indexJSON.areas.id.map((id, i) => `${indexJSON.areas.province[i]}/D/${id}`).sort();
  for (const doc of [obec, all]) {
    const keys = Object.keys(doc.areas);
    assert.equal(keys.length, 1 + 77 + 928);
    assert.deepEqual(keys.filter(k => k.includes('/D/')).sort(), districts, 'every district of the area index, and no other');
    for (const k of keys) if (k !== 'TH') assert.equal(doc.parents[k], k.includes('/') ? k.split('/')[0] : 'TH', k);
    assert.ok(!doc.source.endpoint.includes('://'), 'the route without its host');
  }
});

test('the files: districts add up to the province and provinces to the country, every year; missing is never 0', () => {
  for (const doc of [obec, all]) {
    const value = (at, y) => doc.areas[at].find(p => p[0] === y);
    const years = doc.areas.TH.map(p => p[0]);
    const provinces = Object.keys(doc.areas).filter(k => k !== 'TH' && !k.includes('/'));
    for (const y of years) {
      let country = 0;
      for (const p of provinces) {
        const pv = value(p, y)[1] ?? 0;
        country += pv;
        const ds = Object.keys(doc.areas).filter(k => k.startsWith(`${p}/D/`));
        assert.equal(ds.reduce((s, d) => s + (value(d, y)[1] ?? 0), 0), pv, `${doc.measure.id} ${y} ${p}`);
      }
      assert.equal(country, value('TH', y)[1], `${doc.measure.id} ${y}`);
    }
    for (const series of Object.values(doc.areas)) for (const [, v, state] of series) {
      if (state === 'no_data') assert.equal(v, null, 'no_data carries no number');
      else assert.ok(Number.isInteger(v) && (state === 'measured_zero' ? v === 0 : v > 0), `${state} ${v}`);
    }
  }
});

test('the plan\'s acceptance: the country 8,001,104 (2550) → 6,165,852 (2569); ชนบท 5,163 → 3,804, ลดลง · ต่อเนื่อง', () => {
  const at = (doc, a, y) => doc.areas[a].find(p => p[0] === y)[1];
  assert.equal(at(obec, 'TH', '2007'), 8001104);
  assert.equal(at(obec, 'TH', '2026'), 6165852);
  assert.equal(at(obec, 'KKN/D/4018', '2016'), 5163);
  assert.equal(at(obec, 'KKN/D/4018', '2026'), 3804);
  assert.equal(defaultChip(obec, 'KKN/D/4018'), '10y');
  const d = direction(obec, 'KKN/D/4018', {chip: '10y'});
  assert.equal(directionLabel(d, 'th'), 'ลดลง · ต่อเนื่อง');
  assert.equal(at(all, 'BKK', '2026'), 916683, 'every affiliation in Bangkok, 2569 = the 2569 snapshot of this demo');
});

test('a district: the OBEC line over ten years against the province, then every affiliation as its own line', () => {
  const html = trendBlocks(docs, trendAt({area: {id: '4018', province: 'KKN'}}), {nameOf, lang: 'th'});
  const t = text(html);
  assert.ok(t.includes('อำเภอชนบท · นักเรียนสังกัด สพฐ.: 3,804 คนในปี 2569 จาก 5,163 คนในปี 2559 (−26.3%) · ขอนแก่นช่วงเดียวกัน −14.2% · ลดลง · ต่อเนื่อง: ลดลง 10 ใน 10 ปี'), t.slice(0, 400));
  assert.ok(t.includes('ตั้งแต่ปี 2565 นับทุกสังกัด แยกเป็นอีกเส้นด้านล่าง ไม่ต่อกับเส้น สพฐ.'));
  assert.ok(t.includes('อำเภอชนบท · นักเรียนทุกสังกัด:'), 'every affiliation reads its own sentence');
  assert.equal((html.match(/class="trend"/g) || []).length, 2, 'two readings, two lines');
  assert.ok(html.includes('data-trend-chip="10y" aria-pressed="true"'), 'ten years by default');
  assert.ok(!html.includes('trend-source'), 'no source line of its own: the provenance line names the file');
  assert.ok(!/ไม่ใช่|ยังไม่ได้ตรวจ|อาจเป็น|ไม่ได้แปลว่า|ยืนยันแล้ว|ค่าประมาณ|นับในยอดรวม|โปรดตรวจสอบ/.test(t), 'no caveat on screen');
});

test('a range chip the place cannot offer falls back; the address\'s year is marked; English reads English', () => {
  const tenYears = trendBlocks(docs, 'KKN', {chip: '10y', t: '2020', nameOf, lang: 'th'});
  assert.ok(tenYears.includes('class="trend-t"'), 'the year of the address is marked on the chart');
  const all20 = trendBlocks(docs, 'KKN', {chip: 'all', nameOf, lang: 'th'});
  assert.ok(text(all20).includes('ขอนแก่น · นักเรียนสังกัด สพฐ.: 156,577 คนในปี 2569 จาก 238,675 คนในปี 2550'));
  const en = text(trendBlocks(docs, 'TH', {nameOf, lang: 'en'}));
  assert.ok(en.startsWith(' How have OBEC students here changed') || en.includes('Thailand · Students in OBEC schools:'), en.slice(0, 200));
  assert.ok(!/[฀-๿]/.test(en), 'no Thai left in the English readings of the country');
});

test('a Bangkok district without an OBEC school shows the line of every affiliation alone', () => {
  const html = trendBlocks(docs, 'BKK/D/1018', {nameOf, lang: 'th'});
  assert.equal((html.match(/class="trend"/g) || []).length, 1);
  assert.ok(html.includes('data-measure="students-all"') && !html.includes('trend-split'));
});

test('the views: the section under its heading before the composition, and still one provenance line naming the file', () => {
  const {data, index} = load();
  const rows = data.rows, ctx = {meta: data.meta, unit: unitWords('students'), index, filtered: false};
  const trend = {html: trendBlocks(docs, 'TH', {nameOf}), source: trendSource(obec, 'th')};
  const insight = summarizeAreaInsight(rows, index, {metric: 'students'});
  const overview = renderOverview({insight, summary: summarize(filterAreaRows(rows, new Set(insight.areaIds))), overview: buildOverview(rows, index, {groups: data.groups, metric: 'students'}),
    focusMode: 'auto', provinces: [], unknownProvince: 0, province: '', stations: stationsOf(rows, 'students'), ctx: {...ctx, trend}});
  const area = renderArea(buildAreaProfile(rows, '4018', index, data.groups, {metric: 'students'}), () => '#000',
    {...ctx, trend: {html: trendBlocks(docs, 'KKN/D/4018', {nameOf}), source: trendSource(obec, 'th')}});
  for (const [name, html] of Object.entries({overview, area})) {
    const t = text(html);
    assert.equal((html.match(/class="hint panel-foot provenance"/g) || []).length, 1, `${name}: one provenance line`);
    assert.ok(/จาก CityMETER School 2569 ·[^·]*(?:· [^·]*)?ทะเบียนนักเรียน CityMETER production อ่าน 13 ธ\.ค\. 2569/.test(t), `${name}: the file's source and the day it was read, after this demo's own`);
    assert.ok(t.includes('นักเรียนตามเวลา'), `${name}: the heading`);
    assert.ok(html.indexOf('trend-section') < html.indexOf('ประเภทสถานศึกษา'), `${name}: before the composition`);
  }
  assert.equal(provenance(ctx, 'x').includes('ทะเบียนนักเรียน'), false, 'a view without the section names no file');
});
