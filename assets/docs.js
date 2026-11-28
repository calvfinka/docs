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
  /* pencarian */
  var dlg=$("#sd"),inp=$("#sq"),box=$("#sres"),idx=null,sel=0,cur=[];
  function norm(s){return String(s||"").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"")}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
  function load(){
    if(idx)return Promise.resolve();
    var base=r.getAttribute("data-base")||"/";
    return fetch(base+"assets/search-index.json").then(function(x){return x.json()}).then(function(j){idx=j.map(function(p){p._t=norm(p.t);p._d=norm(p.d);p._b=norm(p.b);p._h=norm(p.h.join(" "));return p})}).catch(function(){idx=[]});
  }
  function score(p,qs){
    var s=0;for(var i=0;i<qs.length;i++){var q=qs[i],hit=0;
      if(p._t.indexOf(q)>-1){s+=10;hit=1}
      if(p._h.indexOf(q)>-1){s+=5;hit=1}
      if(p._d.indexOf(q)>-1){s+=3;hit=1}
      if(p._b.indexOf(q)>-1){s+=1;hit=1}
      if(!hit)return 0}
    return s}
  function snip(p,q){var i=p._b.indexOf(q);if(i<0)return p.d;var a=Math.max(0,i-50);return(a?"…":"")+p.b.slice(a,i+110).trim()+"…"}
  function render(){
    var q=norm(inp.value).trim();
    if(!q){box.innerHTML='<div class="sp-none">Ketik untuk mencari panduan. Contoh: <b>patungan</b>, <b>lupa password</b>, <b>kalender</b>.</div>';cur=[];return}
    var qs=q.split(/\s+/);
    cur=(idx||[]).map(function(p){return{p:p,s:score(p,qs)}}).filter(function(x){return x.s>0}).sort(function(a,b){return b.s-a.s}).slice(0,8);
    sel=0;
    if(!cur.length){box.innerHTML='<div class="sp-none">Tidak ada hasil untuk “'+esc(inp.value)+'”. Coba kata lain, atau tulis ke <a href="mailto:halo@gowithdme.com">halo@gowithdme.com</a>.</div>';return}
    box.innerHTML=cur.map(function(x,i){return'<a href="'+esc(x.p.u)+'"'+(i?'':' class="on"')+'><b>'+esc(x.p.t)+'</b><small>'+esc(x.p.s)+' · '+esc(snip(x.p,qs[0]))+'</small></a>'}).join("")}
  function open(){if(!dlg)return;load().then(render);if(!dlg.open)dlg.showModal();setTimeout(function(){inp.focus();inp.select()},30)}
  function mark(){[].forEach.call(box.querySelectorAll("a"),function(a,i){a.classList.toggle("on",i===sel)});var a=box.querySelectorAll("a")[sel];if(a)a.scrollIntoView({block:"nearest"})}
  if(dlg){
    d.querySelectorAll("[data-search]").forEach(function(b){b.addEventListener("click",open)});
    inp.addEventListener("input",render);
    inp.addEventListener("keydown",function(e){
      if(e.key==="ArrowDown"){e.preventDefault();sel=Math.min(cur.length-1,sel+1);mark()}
      else if(e.key==="ArrowUp"){e.preventDefault();sel=Math.max(0,sel-1);mark()}
      else if(e.key==="Enter"&&cur[sel]){location.href=cur[sel].p.u}
      else if(e.key==="Escape"){e.preventDefault();dlg.close()}});
    dlg.addEventListener("click",function(e){if(e.target===dlg)dlg.close()});
    d.addEventListener("keydown",function(e){
      var t=e.target,typing=t&&/INPUT|TEXTAREA|SELECT/.test(t.tagName);
      if((e.key==="k"&&(e.ctrlKey||e.metaKey))||(e.key==="/"&&!typing)){e.preventDefault();open()}});
  }
})();
