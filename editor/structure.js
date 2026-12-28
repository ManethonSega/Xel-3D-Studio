import { read, check } from './geometry.js';
import { download } from './packing.js';

export async function connectStudy(m, data, split) {
  if (split || (!m.cad && !m.mechanism)) return;
  data.report.analysis = true;
  async function load(a) {
    check(
      a.project === m.project && a.revision === m.revision && a.stepHash === m.asset,
      'Study belongs to different geometry',
    );
    const bytes = await read(a.field);
    const field = JSON.parse(new TextDecoder().decode(bytes));
    data.fields[0] = { ...field, loadCenter: a.fine.loadCenter, fixedCenter: a.fine.fixedCenter };
    data.report.studies[0] = a.fine;
    data.report.studyResult = a;
    m.structural = a;
  }
  if (m.structural) await load(m.structural);
  data.solve = async (q) => {
    let v = (await call('structural', { action: 'solve', project: m.project, base: m.revision, ...q }))
      .structuredContent;
    while (v.ready === false)
      v = (await call('structural', { action: 'status', job: v.job })).structuredContent;
    check(v.structural, v.reason || 'Study did not produce a field');
    await load(v.structural);
  };
  data.exportStudy = () =>
    download(m, 'analysis', new TextEncoder().encode(JSON.stringify(m.structural, null, 2)), 'json');
}

export function studyPanel(r, plot, scale, { sub, btn, selectField, inputField, range, pair, items, esc }) {
  const result = r.studyResult,
    a = result?.assumptions,
    f = result?.fine;
  const kind = r.mechanism?.spec.kind;
  const preset = a?.case || (kind === 'vise' ? 'jaw' : kind === 'car' ? 'roof' : 'solid');
  const opts = (choices) => choices.map((x) => [x, x]);
  const axes = opts(['-X', '+X', '-Y', '+Y', '-Z', '+Z']);
  const field = (id, label, value, unit, min, max) =>
    inputField('fea-' + id, label, a?.[id] ?? value, unit, min, max);
  let body = '';
  if (result) {
    const delta = result.relativeChange;
    const percent = (x) => (x == null ? 'unresolved' : (x * 100).toFixed(1) + '%');
    const value = (x) => (x == null ? 'No positive mode' : Number(x.toPrecision(4)).toString());
    const plotNames = [
      ['stress', 'Stress'],
      ['travel', 'Deflection'],
    ];
    if (f.factor) plotNames.push(['mode', 'Buckling']);
    const band =
      plot === 'mode'
        ? '1 · relative'
        : plot === 'travel'
          ? value(f.displacement) + ' mm'
          : value(f.peak) + ' MPa';
    body += sub(
      'Component results',
      '<p id="feaSource">' +
        esc(
          (a.component || 'Solid') +
            ' · R' +
            result.revision +
            ' · ' +
            a.newtons +
            ' N ' +
            f.direction +
            ' · ' +
            a.material +
            ' · layers ' +
            a.layers,
        ) +
        '</p>' +
        '<div class="switch feaPlots">' +
        plotNames.map(([id, n]) => btn('plot:' + id, '', n, plot === id ? 'on' : 'flat')).join('') +
        '</div>' +
        '<div class="feaBar"></div><div class="between"><small>0</small><small>' +
        esc(band) +
        '</small></div>' +
        (plot === 'mode'
          ? '<p>Normalized mode shape. Amplitude is illustrative.</p>'
          : '<p>Colour follows the undeformed solution. Scale changes the displayed shape only.</p>') +
        '<div class="between"><label for="mag">' +
        (plot === 'mode' ? 'Mode size' : 'Deformation') +
        '</label><b id="magValue">×' +
        scale +
        '</b></div>' +
        range('mag', scale, plot === 'mode' ? 8 : 300, 1, 0, 'Deformation scale') +
        '<div id="feaNumbers">' +
        pair('Peak von Mises', value(f.peak) + ' MPa') +
        pair('95th percentile', value(f.p95) + ' MPa') +
        pair('Layer tension', value(f.layerTension) + ' MPa') +
        pair('Max displacement', value(f.displacement) + ' mm') +
        pair('Buckling factor', value(f.factor)) +
        pair('Ideal critical load', f.factor ? value(f.criticalN) + ' N' : 'Unresolved') +
        '</div>' +
        '<strong class="feaWarn">Screening only · strength inconclusive</strong>' +
        (delta.peak > 0.15
          ? '<p class="feaWarn">Peak stress changed by ' + percent(delta.peak) + ' on refinement.</p>'
          : '') +
        (f.factor > result.stressThresholdMultiplier
          ? '<p>Stress limits come first. The ideal load is not a capacity rating.</p>'
          : '') +
        (f.peak > a.allowable || f.layerTension > a.layerLimit
          ? '<p class="feaWarn">Assumed stress limit exceeded.</p>'
          : '') +
        '<p>' +
        esc(f.support) +
        '</p><p>' +
        esc(f.patch) +
        '</p>' +
        '<details><summary>Refinement and limitations</summary>' +
        pair(
          'Elements',
          [result.initial?.elements, result.coarse.elements, f.elements].filter(Boolean).join(' → '),
        ) +
        pair('Volume error', percent(f.volumeError)) +
        pair('Stress change', percent(delta.peak)) +
        pair('Deflection change', percent(delta.displacement)) +
        pair('Buckling change', percent(delta.factor)) +
        items(result.limits) +
        items(result.connections.map((j) => j.item + ' · ' + j.reason)) +
        '</details>' +
        btn('studyFile', 'down', 'Download report', 'small'),
    );
  }
  if (!r.editable) return body + '<p>Restore this revision to run another study.</p>';
  const cases = [['solid', 'Custom faces']];
  if (kind === 'vise') cases.unshift(['jaw', 'Jaw squeeze']);
  if (kind === 'car') cases.unshift(['roof', 'Roof press']);
  const custom = preset === 'solid';
  return (
    body +
    sub(
      result ? 'Run another study' : 'Structural study',
      '<div id="feaForm">' +
        selectField('fea-case', 'Load case', cases, preset) +
        '<p id="feaPreset" ' +
        (custom ? 'hidden' : '') +
        '>' +
        (kind === 'vise'
          ? 'Right jaw · fixed sole, +X on the pad lands.'
          : 'Chassis · both axle seats fixed, downward roof load.') +
        '</p>' +
        '<div id="feaCustom" ' +
        (custom ? '' : 'hidden') +
        '>' +
        (r.mechanism
          ? selectField(
              'fea-component',
              'Component',
              opts(r.mechanism.components.map((c) => c.name)),
              a?.component,
            )
          : '') +
        selectField('fea-fixed', 'Fixed plane', axes, custom ? a?.fixed || '-X' : '-X') +
        selectField('fea-loaded', 'Load plane', axes, custom ? a?.loaded || '+X' : '+X') +
        selectField('fea-direction', 'Force axis', axes, custom ? a?.direction || '-Z' : '-Z') +
        '</div>' +
        field('newtons', 'Total force', kind === 'vise' ? 100 : 20, 'N', 0.001, 1e6) +
        selectField(
          'fea-material',
          'Material label',
          opts(['Custom', 'PETG', 'PLA', 'ABS']),
          a?.material || 'Custom',
        ) +
        selectField(
          'fea-layers',
          'Layer normal',
          opts(['X', 'Y', 'Z']),
          a?.layers || (kind === 'vise' ? 'X' : 'Z'),
        ) +
        field('E', 'In-plane E', 2000, 'MPa', 1, 5e5) +
        field('ratio', 'Layer E / E', 0.7, '', 0.05, 1) +
        field('nu', 'Poisson ratio', 0.3, '', 0, 0.49) +
        field('allowable', 'Stress limit', 25, 'MPa', 0.01, 5000) +
        field('layerLimit', 'Layer limit', 12, 'MPa', 0.01, 5000) +
        '<p>Illustrative inputs. Enter coupon data for your print. Material names are labels only. Connections are idealized.</p>' +
        btn('solve', '', 'Run analysis', 'solid') +
        '</div>',
    )
  );
}
