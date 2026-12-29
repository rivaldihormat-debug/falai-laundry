import re, sys

def ganti(s, lama, baru, label):
    n = s.count(lama)
    if n != 1:
        print(f"GAGAL ({label}): ditemukan {n}x, diharapkan 1x")
        sys.exit(1)
    return s.replace(lama, baru)

s = open("index.html").read()

# 1. CSS tambahan sebelum </style>
s = ganti(s, "</style>", """
.chart{display:flex;align-items:flex-end;gap:4px;height:90px;margin:10px 0 4px;padding:6px 0;border-bottom:1px solid var(--line)}
.chart b{flex:1;background:linear-gradient(180deg,var(--sun),var(--denim));border-radius:2px 2px 0 0;min-height:2px}
.chart.label{height:auto;border:0;padding-top:0}
.chart.label span{flex:1;text-align:center;font-size:.65rem;color:var(--ink-soft)}
.lap-row{display:flex;gap:8px}
#printarea{display:none}
@media print{
 body>*:not(#printarea){display:none!important}
 #printarea{display:block!important;font:14px 'Space Mono',monospace;color:#000;padding:10px}
 #printarea table{width:100%;border-collapse:collapse;font-size:12px}
 #printarea td,#printarea th{border-bottom:1px dashed #999;padding:3px 2px;text-align:left}
}
</style>""", "css")

# 2. tambah state tanggal laporan
s = ganti(s,
 "let tab='Baru',filter='Semua',cari='',hapus=null,lay,lunas=false;",
 "let tab='Baru',filter='Semua',cari='',hapus=null,lay,lunas=false,labDari,labSampai;",
 "state")

# 3. tambah helper setelah definisi tombol()
s = ganti(s,
 "const tombol=(daftar,aktif,attr)=>daftar.map(x=>`<button type=\"button\" data-${attr}=\"${x}\" class=\"${x===aktif?'on':''}\">${x}</button>`).join('');",
 """const tombol=(daftar,aktif,attr)=>daftar.map(x=>`<button type="button" data-${attr}="${x}" class="${x===aktif?'on':''}">${x}</button>`).join('');

const toCSV=rows=>rows.map(r=>r.map(c=>`"${String(c).replace(/"/g,'""')}"`).join(',')).join('\\r\\n');
function unduh(nama,teks){
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([teks],{type:'text/csv;charset=utf-8;'}));
 a.download=nama;a.click();URL.revokeObjectURL(a.href);
}
function exportCSV(list){
 const head=['Tanggal','Nama','WA','Layanan','Berat(kg)','Total','Status','Bayar'];
 const rows=list.map(o=>[waktu(o.id),o.nama,o.wa,o.layanan,o.berat,o.total,STATUS[o.status],o.lunas?'Lunas':'Belum']);
 unduh('laporan-'+Date.now()+'.csv',toCSV([head,...rows]));
}
function cetak(html){ $('#printarea').innerHTML=html; window.print(); }
function cetakNota(o){
 cetak(`<h3>${esc(d.toko)}</h3><p>${waktu(o.id)}</p>
 <table><tr><td>Pelanggan</td><td>${esc(o.nama)}</td></tr>
 <tr><td>Layanan</td><td>${o.layanan}</td></tr>
 <tr><td>Berat</td><td>${o.berat} kg</td></tr>
 <tr><td>Total</td><td>${rp(o.total)}</td></tr>
 <tr><td>Status bayar</td><td>${o.lunas?'Lunas':'Belum bayar'}</td></tr>
 <tr><td>Status cucian</td><td>${STATUS[o.status]}</td></tr></table>`);
}
function chartHTML(data){
 const max=Math.max(1,...data.map(x=>x.v));
 return `<div class="chart">${data.map(x=>`<b style="height:${Math.max(2,x.v/max*84)}px" title="${x.k}: ${rp(x.v)}"></b>`).join('')}</div>
 <div class="chart label">${data.map(x=>`<span>${x.k}</span>`).join('')}</div>`;
}
function renderLaporan(el){
 const now=new Date();
 if(!labSampai)labSampai=now.toISOString().slice(0,10);
 if(!labDari){const d7=new Date(now);d7.setDate(d7.getDate()-6);labDari=d7.toISOString().slice(0,10);}
 const dari=new Date(labDari+'T00:00:00'),sampai=new Date(labSampai+'T23:59:59');
 const list=d.order.filter(o=>o.id>=dari.getTime()&&o.id<=sampai.getTime());
 const jum=a=>a.reduce((s,o)=>s+o.total,0);
 const harian={};
 for(let i=6;i>=0;i--){const dt=new Date(sampai);dt.setDate(dt.getDate()-i);harian[dt.toLocaleDateString('id-ID',{weekday:'short'})]=0}
 d.order.forEach(o=>{if(!o.dibayar)return;const dt=new Date(o.dibayar);if(dt>=dari&&dt<=sampai){const k=dt.toLocaleDateString('id-ID',{weekday:'short'});if(k in harian)harian[k]+=o.total}});
 const data=Object.entries(harian).map(([k,v])=>({k,v}));
 el.innerHTML=`<div class="row lap-row"><input id="ldari" type="date" value="${labDari}"><input id="lsampai" type="date" value="${labSampai}"></div>
 <div class="nota">Pesanan: <b class="money">${list.length}</b><br>Uang masuk: <b class="money">${rp(jum(list.filter(o=>o.lunas)))}</b><br>Belum dibayar: <b class="money">${rp(jum(list.filter(o=>!o.lunas)))}</b></div>
 ${chartHTML(data)}
 <div class="row"><button id="exp">Export CSV</button><button id="prnt">Cetak laporan</button></div>`;
 $('#ldari').onchange=e=>{labDari=e.target.value;renderLaporan(el)};
 $('#lsampai').onchange=e=>{labSampai=e.target.value;renderLaporan(el)};
 $('#exp').onclick=()=>exportCSV(list);
 $('#prnt').onclick=()=>cetak(`<h3>${esc(d.toko)}</h3><p>${labDari} s/d ${labSampai}</p>
  <table><tr><th>Tgl</th><th>Nama</th><th>Layanan</th><th>Kg</th><th>Total</th><th>Bayar</th></tr>
  ${list.map(o=>`<tr><td>${new Date(o.id).toLocaleDateString('id-ID')}</td><td>${esc(o.nama)}</td><td>${o.layanan}</td><td>${o.berat}</td><td>${rp(o.total)}</td><td>${o.lunas?'Lunas':'Belum'}</td></tr>`).join('')}</table>
  <p>Total: ${rp(jum(list))}</p>`);
}""", "helper")

# 4. ganti blok render tab Laporan jadi panggil renderLaporan
s = ganti(s,
 """else if(tab==='Laporan'){
  const hari=new Date().toDateString(),sama=t=>t&&new Date(t).toDateString()===hari;
  const jum=a=>rp(a.reduce((s,o)=>s+o.total,0));
  el.innerHTML=`<div class="nota">Pesanan hari ini: <b class="money">${d.order.filter(o=>sama(o.id)).length}</b><br>Uang masuk hari ini: <b class="money">${jum(d.order.filter(o=>sama(o.dibayar)))}</b><br>Total belum dibayar: <b class="money">${jum(d.order.filter(o=>!o.lunas))}</b></div>`;
 }else{""",
 "else if(tab==='Laporan')renderLaporan(el);\n else{",
 "laporan")

# 5. tambah tombol export di tab Cucian
s = ganti(s,
 '''el.innerHTML=`<input id="q" placeholder="Cari nama atau nomor" value="${esc(cari)}"><div class="row">${tombol(['Semua','Belum bayar','Lunas','Belum diambil'],filter,'filter')}</div><div id="daftar"></div>`;
  $('#q').oninput=e=>{cari=e.target.value;daftar()};
  daftar();''',
 '''el.innerHTML=`<input id="q" placeholder="Cari nama atau nomor" value="${esc(cari)}"><div class="row">${tombol(['Semua','Belum bayar','Lunas','Belum diambil'],filter,'filter')}<button id="expAll">Export CSV</button></div><div id="daftar"></div>`;
  $('#q').oninput=e=>{cari=e.target.value;daftar()};
  $('#expAll').onclick=()=>{const q=cari.toLowerCase();exportCSV(d.order.filter(o=>(o.nama.toLowerCase().includes(q)||o.wa.includes(q))&&(filter==='Semua'||filter==='Belum bayar'&&!o.lunas||filter==='Lunas'&&o.lunas||filter==='Belum diambil'&&o.status<3)))};
  daftar();''', "cucian-export")

# 6. tombol cetak per nota
s = ganti(s,
 '<button data-wa="${o.id}">Kirim WA</button><button data-hapus="${o.id}">',
 '<button data-wa="${o.id}">Kirim WA</button><button data-cetak="${o.id}">Cetak</button><button data-hapus="${o.id}">',
 "tombol-cetak")

# 7. handler klik tombol cetak
s = ganti(s,
 "else if(s.wa)window.open(link(ambil(s.wa)),'_blank');",
 "else if(s.wa)window.open(link(ambil(s.wa)),'_blank');\n else if(s.cetak)cetakNota(ambil(s.cetak));",
 "klik-cetak")

# 8. area cetak sebelum tutup body
s = ganti(s, '<script>\nconst KEY=', '<div id="printarea"></div>\n<script>\nconst KEY=', "printarea")

open("index.html", "w").write(s)
print("Semua patch berhasil diterapkan.")
