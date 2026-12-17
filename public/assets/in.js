// Nút "In 1 trang A4". Không lưu, không gửi dữ liệu đi đâu.
document.addEventListener('click', function (ev) {
  if (ev.target.closest('[data-in]')) window.print();
});
// Tìm bài: tải chỉ mục tĩnh của site, lọc ngay trên máy. Không gửi từ khoá đi đâu.
(function () {
  var hop = document.getElementById('tim');
  if (!hop) return;
  var o = document.getElementById('o-tim'), ul = document.getElementById('kq-tim'), dem = document.getElementById('kq-dem');
  var ds = [];
  function bo(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd'); }
  fetch(hop.getAttribute('data-chi-muc')).then(function (r) { return r.json(); }).then(function (d) {
    ds = d.map(function (x) { x.k = bo(x.t + ' ' + x.d + ' ' + x.g + ' ' + x.m); return x; });
    loc();
  });
  function loc() {
    var q = bo(o.value).trim(), tu = q.split(/\s+/).filter(Boolean);
    ul.textContent = '';
    if (!tu.length) { dem.textContent = ''; return; }
    var kq = ds.filter(function (x) { return tu.every(function (t) { return x.k.indexOf(t) >= 0; }); }).slice(0, 60);
    dem.textContent = kq.length ? kq.length + (kq.length === 60 ? '+' : '') + ' ' + hop.getAttribute('data-don-vi') : hop.getAttribute('data-het');
    kq.forEach(function (x) {
      var li = document.createElement('li'), a = document.createElement('a'), g = document.createElement('span');
      a.href = x.u; a.textContent = x.t; g.className = 'g'; g.textContent = x.g + ' · ' + x.m;
      var ma = document.createElement('span'); ma.className = 'ma'; ma.textContent = x.m; g.textContent = x.g;
      var sp = document.createElement('span'); sp.appendChild(a); sp.appendChild(g); li.appendChild(ma); li.appendChild(sp); ul.appendChild(li);
    });
  }
  o.addEventListener('input', loc);
})();
