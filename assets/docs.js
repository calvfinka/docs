/*! © 2026 Kalfin Agus Setiawan · GoWithDME. Seluruh hak dilindungi. All rights reserved. Lisensi: https://docs.gowithdme.com/hak-cipta/lisensi-docs-dan-aset/ */
/* docs.gowithdme.com: tema, menu HP, daftar isi, pencarian */
(function(){
  var d=document,r=d.documentElement,K="gwm-theme";
  function $(s,c){return (c||d).querySelector(s)}
  /* menu HP */
  var mb=$("#menuBtn");
  if(mb)mb.addEventListener("click",function(){var o=d.body.classList.toggle("nav-open");mb.setAttribute("aria-expanded",o)});
  d.addEventListener("click",function(e){if(d.body.classList.contains("nav-open")&&!e.target.closest(".nav,#menuBtn"))d.body.classList.remove("nav-open")});
  /* tema (kunci sama dengan situs utama) */
  var tb=$("#themeBtn");
  var MOON='<svg class="i" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>',SUN='<svg class="i" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>';
  function paint(){if(tb)tb.innerHTML=r.getAttribute("data-theme")==="dark"?SUN:MOON}
  if(tb){paint();tb.addEventListener("click",function(){var t=r.getAttribute("data-theme")==="dark"?"light":"dark";r.setAttribute("data-theme",t);try{localStorage.setItem(K,t)}catch(e){}paint()})}
  /* daftar isi: sorot bagian yang sedang dibaca */
  var links=[].slice.call(d.querySelectorAll(".toc a"));
  if(links.length&&"IntersectionObserver" in window){
    var map={};links.forEach(function(a){map[a.getAttribute("href").slice(1)]=a});
    var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){links.forEach(function(a){a.classList.remove("on")});var a=map[en.target.id];if(a)a.classList.add("on")}})},{rootMargin:"-70px 0px -70% 0px"});
    d.querySelectorAll("article h2[id]").forEach(function(h){io.observe(h)});
  }
  /* pencarian (satu mesin untuk kotak dialog dan halaman /search.html) */
  var dlg=$("#sd"),inp=$("#sq"),box=$("#sres"),idx=null,err=false,pend=null,sel=0,cur=[];
  var pi=$("#spq"),pl=$("#spl"),ps=$("#spst"),pe=$("#spex"),psel=0,pcur=[];
  function norm(s){return String(s||"").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"")}
  function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]})}
  function load(){
    if(idx)return Promise.resolve();
    if(pend)return pend;
    var base=r.getAttribute("data-base")||"/";
    pend=fetch(base+"assets/search-index.json").then(function(x){if(!x.ok)throw 0;return x.json()}).then(function(j){if(!Array.isArray(j))throw 0;idx=j.map(function(p){p._t=norm(p.t);p._d=norm(p.d);p._b=norm(p.b);p._h=norm(p.h.join(" "));return p});err=false}).catch(function(){err=true}).then(function(){pend=null});
    return pend}
  function score(p,qs){
    var s=0;for(var i=0;i<qs.length;i++){var q=qs[i],hit=0;
      if(p._t.indexOf(q)>-1){s+=10;hit=1}
      if(p._h.indexOf(q)>-1){s+=5;hit=1}
      if(p._d.indexOf(q)>-1){s+=3;hit=1}
      if(p._b.indexOf(q)>-1){s+=1;hit=1}
      if(!hit)return 0}
    return s}
  function find(q,n){var qs=q.split(/\s+/);return(idx||[]).map(function(p){return{p:p,s:score(p,qs)}}).filter(function(x){return x.s>0}).sort(function(a,b){return b.s-a.s}).slice(0,n)}
  function snip(p,q){var i=p._b.indexOf(q);if(i<0)return p.d;var a=Math.max(0,i-50);return(a?"…":"")+p.b.slice(a,i+110).trim()+"…"}
  var EN=r.lang==="en",L=EN?{err:'Search could not be loaded. Check your connection, then <button type="button" class="lnk" data-retry>try again</button>. The guides can still be opened from the menu.',none:function(v){return'No results for “'+esc(v)+'”. Try another word, or write to <a href="mailto:halo@gowithdme.com">halo@gowithdme.com</a>.'},load:"Loading guides…",hint:'Type to search the guides. Examples: <b>invite</b>, <b>forgot password</b>, <b>safety</b>.',nokw:"No keyword yet. Type in the box above, or pick one of the examples.",res:" results for “"}:null;
  var ERR='Pencarian belum bisa dimuat. Periksa koneksi, lalu <button type="button" class="lnk" data-retry>coba lagi</button>. Panduan tetap bisa dibuka lewat menu.';
  var NONE=EN?L.none:function(v){return'Tidak ada hasil untuk “'+esc(v)+'”. Coba kata lain, atau tulis ke <a href="mailto:halo@gowithdme.com">halo@gowithdme.com</a>.'};
  /* kotak dialog */
  function render(){
    var q=norm(inp.value).trim();
    if(err){box.innerHTML='<div class="sp-none">'+(EN?L.err:ERR)+'</div>';cur=[];return}
    if(!idx){box.innerHTML='<div class="sp-none">'+(EN?L.load:"Memuat panduan…")+'</div>';cur=[];return}
    if(!q){box.innerHTML='<div class="sp-none">'+(EN?L.hint:"Ketik untuk mencari panduan. Contoh: <b>patungan</b>, <b>lupa password</b>, <b>kalender</b>.")+'</div>';cur=[];return}
    cur=find(q,8);sel=0;
    if(!cur.length){box.innerHTML='<div class="sp-none">'+NONE(inp.value)+'</div>';return}
    var q0=q.split(/\s+/)[0];
    box.innerHTML=cur.map(function(x,i){return'<a href="'+esc(x.p.u)+'"'+(i?'':' class="on"')+'><b>'+esc(x.p.t)+'</b><small>'+esc(x.p.s)+' · '+esc(snip(x.p,q0))+'</small></a>'}).join("")}
  /* halaman Search */
  function prender(){
    var raw=pi.value.slice(0,100),q=norm(raw).trim();
    try{history.replaceState(null,"",q?"?q="+encodeURIComponent(raw.trim()):location.pathname)}catch(e){}
    pl.innerHTML="";pcur=[];psel=0;pe.hidden=!!q;
    if(err){ps.innerHTML=EN?L.err:ERR;return}
    if(!idx){ps.textContent=EN?L.load:"Memuat panduan…";return}
    if(!q){ps.textContent=EN?L.nokw:"Belum ada kata kunci. Ketik di kotak atas, atau pilih salah satu contoh.";return}
    pcur=find(q,20);
    if(!pcur.length){ps.innerHTML=NONE(raw);return}
    ps.textContent=pcur.length+(EN?L.res:" hasil untuk “")+raw.trim()+"”";
    pl.innerHTML=pcur.map(function(x,i){var p=x.p;return'<li><a href="'+esc(p.u)+'"'+(i?'':' class="on"')+'><small>'+esc(p.s)+'</small><b>'+esc(p.t)+'</b><span>'+esc(p.d)+'</span><em>'+esc(p.u)+'</em></a></li>'}).join("")}
  function pmark(){[].forEach.call(pl.querySelectorAll("a"),function(a,i){a.classList.toggle("on",i===psel)});var a=pl.querySelectorAll("a")[psel];if(a)a.scrollIntoView({block:"nearest"})}
  function refresh(){if(dlg&&dlg.open)render();if(pi)prender()}
  d.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest("[data-retry]");if(b){e.preventDefault();load().then(refresh)}});
  function open(){
    if(pi){pi.focus();pi.select();return}
    if(!dlg)return;load().then(render);render();if(!dlg.open)dlg.showModal();setTimeout(function(){inp.focus();inp.select()},30)}
  function mark(){[].forEach.call(box.querySelectorAll("a"),function(a,i){a.classList.toggle("on",i===sel)});var a=box.querySelectorAll("a")[sel];if(a)a.scrollIntoView({block:"nearest"})}
  d.querySelectorAll("[data-search]").forEach(function(b){b.addEventListener("click",open)});
  if(dlg){
    inp.addEventListener("input",render);
    inp.addEventListener("keydown",function(e){
      if(e.key==="ArrowDown"){e.preventDefault();sel=Math.min(cur.length-1,sel+1);mark()}
      else if(e.key==="ArrowUp"){e.preventDefault();sel=Math.max(0,sel-1);mark()}
      else if(e.key==="Enter"&&cur[sel]){location.href=cur[sel].p.u}
      else if(e.key==="Escape"){e.preventDefault();dlg.close()}});
    dlg.addEventListener("click",function(e){if(e.target===dlg)dlg.close()});
  }
  if(pi){
    var q0=null;try{q0=new URLSearchParams(location.search).get("q")}catch(e){}
    if(q0)pi.value=q0.slice(0,100);
    prender();load().then(prender);
    pi.addEventListener("input",prender);
    pi.addEventListener("keydown",function(e){
      if(e.key==="ArrowDown"){e.preventDefault();psel=Math.min(pcur.length-1,psel+1);pmark()}
      else if(e.key==="ArrowUp"){e.preventDefault();psel=Math.max(0,psel-1);pmark()}
      else if(e.key==="Enter"){e.preventDefault();if(pcur[psel])location.href=pcur[psel].p.u}
      else if(e.key==="Escape"&&pi.value){e.preventDefault();pi.value="";prender()}});
    d.querySelectorAll("[data-q]").forEach(function(b){b.addEventListener("click",function(){pi.value=b.getAttribute("data-q");prender();pi.focus()})});
    if(window.matchMedia&&matchMedia("(hover:hover)").matches&&!q0)pi.focus();
  }
  if(dlg||pi){
    d.addEventListener("keydown",function(e){
      var t=e.target,typing=t&&/INPUT|TEXTAREA|SELECT/.test(t.tagName);
      if((e.key==="k"&&(e.ctrlKey||e.metaKey))||(e.key==="/"&&!typing)){e.preventDefault();open()}});
  }
})();

/* Pelacak kunjungan untuk Panel Admin > Statistik > Situs Lain */
;(function(){
  try{
    if(window.__gwmTrack)return;window.__gwmTrack=1;var site="docs";
    var url="https://jhqkylnqvhrljpaknjcg.supabase.co",key="sb_publishable_WEpourxfk4IKga2XyxKucQ_hkmxuJnY";
    if(!site||!url||!key)return;
    if(navigator.doNotTrack==="1"||window.doNotTrack==="1")return;
    try{if(localStorage.getItem("gwm_notrack")==="1")return}catch(e){}
    var vid="";try{vid=localStorage.getItem("gwm_sv")||"";if(!/^[A-Za-z0-9_-]{8,40}$/.test(vid)){vid=(Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2)+Date.now().toString(36)).slice(0,22);localStorage.setItem("gwm_sv",vid)}}catch(e){return}
    var w=window.innerWidth||1024,device=w<600?"mobile":w<1024?"tablet":"desktop",lang=(navigator.language||"").slice(0,2).toLowerCase(),ref="";
    try{if(document.referrer){var h=new URL(document.referrer).hostname;if(h!==location.hostname)ref=h}}catch(e){}
    function send(kind,target){
      try{var p=(location.pathname||"/").slice(0,200);if(p.charAt(0)!=="/")p="/"+p;
        fetch(url+"/rest/v1/rpc/site_track",{method:"POST",keepalive:true,headers:{"Content-Type":"application/json",apikey:key,Authorization:"Bearer "+key},
          body:JSON.stringify({p_site:site,p_kind:kind,p_path:p,p_target:target||null,p_vid:vid,p_device:device,p_lang:lang||null,p_ref:ref||null})}).catch(function(){})}catch(e){}}
    send("view");
    var last="",lastAt=0;
    document.addEventListener("click",function(ev){
      try{var el=ev.target&&ev.target.closest?ev.target.closest("[data-track],a[href]"):null;if(!el)return;var t=el.getAttribute("data-track");
        if(!t){var a=el.tagName==="A"?el:null;if(!a)return;var u=new URL(a.href,location.href);if(!/^https?:$/.test(u.protocol)||u.hostname===location.hostname)return;t="keluar: "+u.hostname}
        var now=Date.now();if(t===last&&now-lastAt<1500)return;last=t;lastAt=now;send("click",t)}catch(e){}
    },true);
  }catch(e){}
})();
