/**
 * School · students over time (time-series plan TS-10), read with the shared trend module (citymeter-shell 0.7.0,
 * js/shell/trend.js) the way every demo reads a series.
 *
 * Two files, never joined into one line (scripts/build-trend.py):
 *   data/trend/students-obec.json   students in OBEC schools, 2007–2026 — one definition, so twenty years read in one line
 *   data/trend/students-all.json    students in every affiliation production reports, 2022–2026
 * Before 2022 production reports OBEC schools only, so a line of every affiliation starts in 2022.
 *
 * Shown for the students measure only (the measure is a contract: the trend counts students, never records), on the
 * country and province overview and on a district, each against the area above it (district → province → country).
 * The pieces are the module's own — the question, the sentence, the chart, the badge, the table behind “ดูเป็นตาราง”,
 * the range chips — without its source line: this demo's views end with exactly one provenance line, which names the
 * file's source (`trendSource`). Default range: ten years where the file offers it. `t` (the address's period) marks a
 * year on the chart.
 */
import {summaryText, chartHtml, badgeHtml, tableHtml, chipsHtml, chipsOf, direction, periodLabel, dateLabel, isMeasured, TREND_SCHEMA} from './shell/trend.js';

export const TREND_FILES = Object.freeze({obec: 'data/trend/students-obec.json', all: 'data/trend/students-all.json'});

const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));

/** The trend address of a place: TH for the country, the province code, or a district `KKN/D/4006`. */
export function trendAt({province = '', area = null} = {}) {
  if (area?.id && area.province) return `${area.province}/D/${area.id}`;
  return province || 'TH';
}

/** A file is usable when it is the contract and names the measure this view expects. */
export const validTrend = (doc, id) => doc?.schema === TREND_SCHEMA && doc.measure?.id === id && doc.areas && typeof doc.areas === 'object';

/** Ten years where the area's latest definition holds ten, else every year. */
export function defaultChip(doc, at) {
  const ids = chipsOf(doc, at);
  return ids.includes('10y') ? '10y' : 'all';
}

function block(doc, at, {chip, t, nameOf, lang, chips = true}) {
  const e = lang === 'en';
  const question = e ? doc.display?.questionEn : doc.display?.question;
  return `<div class="trend" data-schema="${TREND_SCHEMA}" data-measure="${esc(doc.measure.id)}" data-scale="${esc(doc.display?.scale || 'landometer-series-10-v8')}">`
    + (question ? `<p class="trend-question">${esc(question)}</p>` : '')
    + `<p class="trend-summary">${esc(summaryText(doc, at, {chip, lang, nameOf}))}</p>`
    + chartHtml(doc, at, {chip, lang, nameOf, t})
    + badgeHtml(direction(doc, at, {chip}), {lang})
    + `<details class="trend-table-fold"><summary>${e ? 'Show as a table' : 'ดูเป็นตาราง'}</summary>${tableHtml(doc, at, {chip, lang, nameOf})}</details>`
    + (chips ? chipsHtml(doc, at, {chip, lang}) : '')
    + '</div>';
}

/**
 * The readings of one place: OBEC students over twenty years with the range chips, then every affiliation since 2022
 * as its own line. Empty when the file has no row for the place (the section is then left out, never drawn empty).
 */
export function trendBlocks(docs, at, {chip = '', t = '', nameOf = a => a, lang = 'th'} = {}) {
  const e = lang === 'en';
  const has = doc => (doc?.areas?.[at] || []).some(p => isMeasured(p[2]));
  // A district with no OBEC school in any year (three in Bangkok) shows the line of every affiliation alone.
  const main = has(docs?.obec) ? block(docs.obec, at, {chip: chipFor(docs.obec, at, chip), t, nameOf, lang}) : '';
  if (!has(docs?.all)) return main;
  const from = periodLabel(docs.all.time.start, lang);
  const split = main ? `<p class="hint trend-split">${e ? `From ${from} every affiliation is counted: its own line below, kept apart from the OBEC line` : `ตั้งแต่ปี ${from} นับทุกสังกัด แยกเป็นอีกเส้นด้านล่าง ไม่ต่อกับเส้น สพฐ.`}</p>` : '';
  return main + split + block(docs.all, at, {chip: 'all', t, nameOf, lang, chips: false});
}

/** The reader's chip where this place offers it, else the default (a district may hold fewer years than the last one). */
function chipFor(doc, at, chip) {
  return chip && chipsOf(doc, at).includes(chip) ? chip : defaultChip(doc, at);
}

/** The file's source as one part of the view's provenance line, in the page's language (the date the file was read). */
export function trendSource(doc, lang = 'th') {
  const read = dateLabel(doc.source.retrievedAt, lang);
  return lang === 'en' ? `CityMETER production student register, read ${read}` : `ทะเบียนนักเรียน CityMETER production อ่าน ${read}`;
}
