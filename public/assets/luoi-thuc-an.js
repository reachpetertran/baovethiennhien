// Bỏ một loài khỏi lưới thức ăn. Cùng công thức với can_bang() trong _build/luoi_thuc_an.py. Không lưu, không gửi dữ liệu.
(function () {
  'use strict';
  const D = JSON.parse(document.getElementById('du-lieu').textContent), C = D.chu, goc = document.getElementById('luoi-an');
  const $ = id => document.getElementById(id), node = {}, L = {}, bo = new Set(), diu = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let cho = null, doan = null, khung = 0, truoc = 0;
  const TAT = D.thu_tu, keAn = {}; TAT.forEach(k => { L[k] = 1; keAn[k] = TAT.filter(x => D.an[x].includes(k)); });
  const tb = (ds, G) => ds.reduce((a, x) => a + G[x], 0) / ds.length, thuong = k => D.ten[k].toLowerCase();
  const muc = v => v < .02 ? 0 : v < .7 ? 1 : v < .9 ? 2 : v <= 1.1 ? 3 : v <= 1.3 ? 4 : 5;

  function buoc(G, h) {
    const m = {}; let doi = 0;
    for (const k of TAT) { const an = D.an[k], th = an.length ? tb(an, G) : 1; m[k] = bo.has(k) || (an.length && th < .02) ? 0 : Math.max(0, Math.min(2.2, Math.pow(th, .8) * (keAn[k].length ? 1.9 - .9 * tb(keAn[k], G) : 1))); }
    for (const k of TAT) { const d = (m[k] - G[k]) * h; G[k] += d; doi = Math.max(doi, Math.abs(d) / h); }
    return doi;
  }
  function dich() { const G = {}; TAT.forEach(k => G[k] = bo.has(k) ? 0 : 1); for (let i = 0; i < 3000; i++) buoc(G, .05); return G; }

  function ve() {
    for (const k of TAT) {
      const g = node[k], m = muc(L[k]), mat = bo.has(k);
      g.querySelector('.ve').setAttribute('transform', `scale(${Math.min(1.3, .45 + .55 * Math.sqrt(Math.max(0, L[k]))).toFixed(3)})`);
      g.setAttribute('class', 'loai' + (mat ? ' da-bo' : m === 0 ? ' het' : m < 3 ? ' xuong' : m > 3 ? ' len' : '') + (cho === k ? ' cho' : ''));
      g.setAttribute('aria-pressed', mat); g.setAttribute('aria-label', D.ten[k] + ': ' + (mat ? C.da_bo.split(':')[0] : D.muc[m]));
    }
    goc.querySelectorAll('.canh').forEach(c => c.classList.toggle('mo', muc(L[c.dataset.tu]) === 0 || muc(L[c.dataset.den]) === 0));
  }
  function chay(t) {
    const dt = Math.min(.05, (t - truoc) / 1000 || .016); truoc = t; const doi = buoc(L, dt * 1.6); ve();
    if (doi > .004) khung = requestAnimationFrame(chay); else { khung = 0; Object.assign(L, dich()); ve(); }
  }
  function tinhLai() { cancelAnimationFrame(khung); bo.forEach(k => L[k] = 0); if (diu) { Object.assign(L, dich()); return ve(); } truoc = performance.now(); khung = requestAnimationFrame(chay); }

  function ketQua() {
    const G = dich(), con = TAT.filter(k => !bo.has(k)), loc = f => con.filter(k => f(muc(G[k]))).map(thuong).join(', ');
    $('moi').hidden = bo.size > 0; $('hoi').hidden = true; $('kq').hidden = !bo.size; if (!bo.size) return;
    $('kq-ten').textContent = C.da_bo.replace('{x}', [...bo].map(thuong).join(', '));
    const mot = bo.size === 1 ? D.hoi[[...bo][0]] : null;
    $('kq-doan').hidden = !(mot && doan !== null);
    if (mot && doan !== null) { const m = muc(G[mot[0]]), that = m < 3 ? 0 : m === 3 ? 1 : 2; $('kq-doan').textContent = (that === doan ? C.dung : C.sai).replace('{X}', D.ten[mot[0]]).replace('{x}', D.ten[mot[0]].toLowerCase()).replace('{m}', D.muc[m]); $('kq-doan').className = that === doan ? 'dung' : 'sai'; }
    $('kq-vi').hidden = !mot; $('kq-vi').textContent = mot ? mot[2] : '';
    const ds = [[C.len, loc(m => m > 3)], [C.xuong, loc(m => m === 1 || m === 2)], [C.mat, loc(m => m === 0)], [C.cu, loc(m => m === 3)]].filter(x => x[1]);
    $('kq-ds').replaceChildren(...ds.map(([c, x]) => { const li = document.createElement('li'); li.textContent = c.replace('{x}', x); return li; }));
    $('kq-tiep').textContent = con.every(k => muc(G[k]) === 0) ? C.tat : C.tiep;
  }
  function hienPhieu() { const r = $('phieu').getBoundingClientRect(); if (r.top > innerHeight - 160) $('phieu').scrollIntoView({ block: 'end', behavior: diu ? 'auto' : 'smooth' }); }
  function cham(k) {
    if (!bo.size && cho !== k) { // loài đầu tiên: hỏi đoán trước khi bỏ
      cho = k; doan = null; $('moi').hidden = true; $('kq').hidden = true; $('hoi').hidden = false; $('hoi-ten').textContent = C.bo.replace('{x}', thuong(k)); $('hoi-cau').textContent = D.hoi[k][1]; ve(); return hienPhieu();
    }
    if (!bo.size) return;
    doan = null; if (bo.has(k)) { bo.delete(k); L[k] = Math.max(L[k], .3); for (const x of TAT) if (!bo.has(x)) L[x] = Math.max(L[x], .1); } else bo.add(k);
    ketQua(); tinhLai();
  }
  goc.addEventListener('click', ev => {
    const n = ev.target.closest('.loai'), b = ev.target.closest('button');
    if (n) cham(n.dataset.id);
    else if (b && b.dataset.doan) { doan = +b.dataset.doan; bo.add(cho); cho = null; ketQua(); tinhLai(); hienPhieu(); }
    else if (b && b.id === 've-het') { bo.clear(); doan = cho = null; TAT.forEach(k => L[k] = Math.max(L[k], .3)); ketQua(); tinhLai(); }
  });
  goc.addEventListener('keydown', ev => { const n = ev.target.closest('.loai'); if (n && (ev.key === 'Enter' || ev.key === ' ')) { ev.preventDefault(); cham(n.dataset.id); } });
  goc.querySelectorAll('.loai').forEach(g => { node[g.dataset.id] = g; g.setAttribute('role', 'button'); g.setAttribute('tabindex', '0'); });
  goc.classList.add('co-js'); $('phieu').hidden = false; ve();
})();
