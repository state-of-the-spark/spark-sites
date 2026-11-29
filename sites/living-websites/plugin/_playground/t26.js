// t26: Gravity Forms entries marked spam or trashed are never counted as leads. Sends no email (the hook is fired directly). Run: node t26.js
const { BASE, UA, tool, admin, check, summary, events, hex16, cleanup } = require('./lib');

(async () => {
  const lint = await tool('run', '&f=lint.php');
  check('every plugin PHP file parses', /linted=\d+ errors=0/.test(lint), lint);
  const a = await admin();
  await cleanup(true);
  await tool('clearlog');
  const r = await a.api('POST', '/tests', { name: 'spam gate', element_type: 'selector', target: '.header-cta', hypothesis: 'spam', tier: 1, start: true, sessions_14d: 500, variants: { A: { label: 'A' }, B: { label: 'B', changes: [{ op: 'text', value: 'x' }] } } });
  const id = r.body.id || (r.body.experiment && r.body.experiment.id);
  check('test started', r.status < 300 && id > 0, r);

  // One fresh visitor per case, with the same cookies a real visitor carries.
  async function submit(status) {
    const vid = hex16(), sid = hex16();
    const cookie = `playground_auto_login_already_happened=1; spark_living=${vid}.5000; spark_living_sid=${sid}; spark_living_a=${id}:B`;
    const q = status === null ? '' : `&status=${status}`;
    const res = await fetch(`${BASE}/test-tools/tool.php?a=run&f=fireform.php${q}`, { headers: { cookie, 'user-agent': UA } });
    const out = await res.text();
    return { out, rows: await events(`visitor_id='${vid}'`) };
  }
  for (const [status, want] of [['active', 1], ['spam', 0], ['trash', 0], [null, 1]]) {
    const s = await submit(status);
    const label = status === null ? 'entry without a status' : `${status} entry`;
    check(`${label}: ${want ? 'counted as one lead' : 'not counted'}`, /fired/.test(s.out) && s.rows.length === want && s.rows.every((x) => x.event_type === 'form_submit'), s);
  }
  const log = await tool('log');
  check('no PHP errors from the plugin', !/spark-living/i.test(log), log.slice(-600));
  await cleanup(true);
  process.exit(summary('t26') ? 0 : 1);
})();
