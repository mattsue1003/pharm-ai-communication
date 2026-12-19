// 積分申請用 PDF：每頁一張 16:9，互動題展開成題目＋答案。
// 用法：先開本機伺服器（port 8791），再跑 node pdf.cjs 輸出檔名.pdf
const puppeteer = require('/Users/matt/Claude/影片/功能性訓練/node_modules/puppeteer-core');
(async () => {
  const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new' });
  const p = await b.newPage();
  await p.setViewport({ width: 1280, height: 779 });
  await p.goto('http://localhost:8791/index.html?pdf=' + Date.now(), { waitUntil: 'networkidle0' });
  const shots = {};
  for (const src of await p.$$eval('iframe', f => f.map(x => x.src))) {
    const q = await b.newPage(); await q.setViewport({ width: 1280, height: 760 });
    try { await q.goto(src, { waitUntil: 'networkidle2', timeout: 30000 }); await new Promise(r => setTimeout(r, 1500)); shots[src] = 'data:image/jpeg;base64,' + await q.screenshot({ type: 'jpeg', quality: 80, encoding: 'base64' }); } catch (e) { console.log('iframe shot fail', src); }
    await q.close();
  }
  await p.evaluate(async (shots) => {
    document.querySelectorAll('iframe').forEach(f => { if (/youtube/.test(f.src)) { f.remove(); return; } if (shots[f.src]) { const i = new Image(); i.src = shots[f.src]; i.style.cssText = 'width:100%;height:100%;object-fit:contain;object-position:top;border:1px solid var(--line);border-radius:10px;background:#fff'; f.replaceWith(i); } });
    document.querySelectorAll('[data-sort]').forEach(g => { [...g.querySelectorAll('.pool button')].sort((x, y) => x.dataset.n - y.dataset.n).forEach(x => x.click()); });
    document.querySelectorAll('[data-match]').forEach(g => { const L = [...g.querySelectorAll('.l button')], R = [...g.querySelectorAll('.r button')]; L.forEach(l => { const r = R.find(x => x.dataset.k === l.dataset.k); if (r) r.parentNode.appendChild(r); }); L.forEach(l => { l.click(); const r = R.find(x => x.dataset.k === l.dataset.k); if (r) r.click(); }); });
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    // 互動搶答、投票 → 靜態題目
    const SETS = JSON.parse(document.getElementById('live-sets').textContent);
    document.querySelectorAll('[data-live]').forEach(el => {
      const S = SETS[el.dataset.live];
      if (S.poll) {
        el.innerHTML = '<div class="pq pq-poll' + (S.qs.length > 1 ? ' pqm' : '') + '"><p class="pq-lab">即時調查（手機掃 QR 作答）</p>' + S.qs.map((q, n) => (S.qs.length > 1 ? '<p class="pq-pt"><b>' + (n + 1) + '. ' + esc(q.t) + '</b>' + (q.multi ? '（可複選）' : '') + '</p>' : '') + (q.text ? '<p class="pq-note">手機輸入一句話，顯示在大螢幕的留言牆。</p>' : '<div class="pq-opts">' + q.o.map((t, i) => '<span><i>' + (i + 1) + '</i>' + esc(t) + '</span>').join('') + '</div>')).join('') + '<p class="pq-note">' + esc(S.intro) + '</p></div>';
      } else {
        el.innerHTML = '<div class="pq' + (S.qs.length > 5 ? ' pq2' : '') + '">' + S.qs.map((q, n) => '<div class="pq-q"><b>' + (n + 1) + '. ' + esc(q.t) + '</b><p>' + q.o.map((t, i) => '<span' + (i === q.ok ? ' class="ok"' : '') + '>' + '①②③④'[i] + ' ' + esc(t) + '</span>').join('') + '</p><small>' + esc(q.exp) + '</small></div>').join('') + '</div>';
      }
    });
    document.querySelectorAll('[data-quiz] [data-ok]').forEach(x => x.click());
    document.querySelectorAll('.flip').forEach(x => x.click());
    document.querySelectorAll('img').forEach(i => { i.loading = 'eager'; });
    const st = document.createElement('style');
    st.textContent = `
      @page{size:1280px 720px;margin:0}
      *{animation:none!important;transition:none!important}
      html,body{background:#fff!important;margin:0!important;height:auto!important;overflow:visible!important}
      header,.bar,.progress,.navbtn,.ctas,.lightbox,.zbox,.toc,#toc,.confetti{display:none!important}
      .viewport{position:static!important;display:block!important;padding:0!important;overflow:visible!important;inset:auto!important}
      .stage{transform:none!important;width:1280px!important;height:auto!important;display:block!important;max-width:none!important;margin:0!important}
      .slide{display:flex!important;position:relative!important;inset:auto!important;width:calc(1280px/var(--z,1))!important;height:calc(720px/var(--z,1))!important;box-sizing:border-box;break-after:page;page-break-after:always;overflow:hidden!important;box-shadow:none!important;border-radius:0!important;opacity:1!important;transform:none!important;visibility:visible!important}
      .slide{background:var(--paper)!important}
      .copy,.tap,.pollbar,.timer button{display:none!important}
      .live-music,.bgm-btn,.bgm-pan,.vsub{display:none!important}.dlg-play,.take>summary{display:none!important}.lti{padding:5px 14px!important;font-size:19px!important}.lti i{width:34px!important;height:34px!important;font-size:19px!important}.ltg{gap:7px!important}.chatcue{padding:6px 14px!important;font-size:17px!important}.take>div{position:static!important;box-shadow:none!important;animation:none!important;padding:10px 14px!important}.take>div>b{font-size:17px!important;margin-bottom:6px!important}.take li{font-size:15px!important}.take ol{gap:4px!important}.pq{display:flex;flex-direction:column;gap:6px;justify-content:center}.pq.pq2{display:grid;grid-template-columns:1fr 1fr;gap:8px 18px;align-content:center}.pq-pt{margin:4px 0 0;font-size:18px}.pq2 .pq-q{padding:4px 14px}.pq2 .pq-q b{font-size:15.5px;line-height:1.35;display:block}.pq2 .pq-q p{font-size:13.5px;gap:2px 16px;margin:2px 0}.pq2 .pq-q small{font-size:12px;line-height:1.4;display:block}.pq-poll.pqm{gap:6px!important}.pqm .pq-opts{gap:8px}.pqm .pq-opts span{padding:8px 14px;font-size:17px;border-radius:10px}.pqm .pq-opts i{width:28px;height:28px;border-radius:7px;font-size:14px}.pqm .pq-note{font-size:15px}
      .pq-q{border:1px solid var(--line);border-left:6px solid var(--mag);border-radius:10px;padding:6px 18px;background:var(--paper)}
      .pq-q b{font-size:20px}.pq-q p{margin:4px 0;display:flex;flex-wrap:wrap;gap:6px 22px;font-size:17px}
      .pq-q span.ok{font-weight:900;text-decoration:underline;text-decoration-thickness:3px;text-decoration-color:var(--green)}
      .pq-q small{font-size:14.5px;color:var(--muted)}
      .pq.pq-poll{gap:22px}.pq-lab{font-size:16px;font-weight:800;color:var(--muted);margin:0;letter-spacing:.08em}
      .pq-opts{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
      .pq-opts span{border:1.5px solid var(--line);border-radius:14px;padding:26px 22px;font-size:26px;font-weight:900;display:flex;gap:14px;align-items:center;background:var(--paper)}
      .pq-opts i{font-style:normal;display:grid;place-items:center;width:42px;height:42px;border-radius:10px;background:var(--ink);color:var(--paper);font-family:var(--f-display);flex:none}
      .pq-note{font-size:18px;color:var(--muted);margin:0}
    `;
    document.head.appendChild(st);
    await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
    await document.fonts.ready;
    document.querySelectorAll('details.take').forEach(d=>d.open=true); if (window.deckFitAll) window.deckFitAll();
  }, shots);
  await new Promise(r => setTimeout(r, 1500));
  const info = await p.evaluate(() => {
    const ss = [...document.querySelectorAll('.slide')];
    return { n: ss.length, over: ss.map((s, i) => [i + 1, s.scrollHeight - s.clientHeight]).filter(x => x[1] > 1), broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.src.split('/').pop()) };
  });
  console.log(JSON.stringify(info));
  await p.pdf({ path: process.argv[2], width: '1280px', height: '720px', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await b.close();
})();
// 輸出後請用 PyMuPDF 存一次 garbage=4（字形去重），檔案會從約 30 MB 降到約 12 MB：
// python3 -c "import pymupdf,sys;d=pymupdf.open(sys.argv[1]);d.save(sys.argv[2],garbage=4,deflate=True)" 原檔.pdf 新檔.pdf
