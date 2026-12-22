(function(){
  var $=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));};
  /* стрічка: на широкому екрані опис праворуч, на телефоні — під натиснутим рядком */
  var bs=$('.vl-b'),panel=document.getElementById('vlPanel');
  function pick(b,hash){bs.forEach(function(x){var on=x===b;x.setAttribute('aria-pressed',String(on));document.getElementById(x.getAttribute('aria-controls')).classList.toggle('on',on);});
    if(panel)panel.innerHTML=document.getElementById(b.getAttribute('aria-controls')).innerHTML;
    if(hash)try{history.replaceState(null,'','#'+b.dataset.id);}catch(e){}}
  bs.forEach(function(b){b.addEventListener('click',function(){pick(b,true);});});
  if(bs.length){var h=location.hash.slice(1),f=bs.filter(function(b){return b.dataset.id===h;})[0];pick(f||bs.filter(function(b){return b.dataset.id==='yurii';})[0]||bs[0]);if(f)f.scrollIntoView({block:'center'});}
  /* текст документа */
  $('.vl-sw').forEach(function(sw){var t=$('button',sw);t.forEach(function(b){b.addEventListener('click',function(){t.forEach(function(x){var on=x===b;x.setAttribute('aria-selected',String(on));document.getElementById(x.getAttribute('aria-controls')).hidden=!on;});});});});
  /* скани */
  var big=document.getElementById('vlBig'),lb=document.getElementById('vlLb');
  if(big){var im=big.querySelector('img'),th=$('.vl-th button'),L=th.length?th.map(function(b){return b.dataset.src;}):[im.getAttribute('src')],k=0,li=lb.querySelector('img');
    var go=function(i){k=(i+L.length)%L.length;im.src=L[k];big.scrollTop=0;if(lb.classList.contains('on'))li.src=L[k];th.forEach(function(b,j){b.setAttribute('aria-pressed',String(j===k));});};
    th.forEach(function(b,i){b.addEventListener('click',function(){go(i);});});
    var close=function(){lb.classList.remove('on','z');document.body.style.overflow='';big.focus();};
    big.addEventListener('click',function(){li.src=L[k];lb.classList.add('on');document.body.style.overflow='hidden';document.getElementById('vlX').focus();});
    document.getElementById('vlX').onclick=close;document.getElementById('vlP').onclick=function(){go(k-1);};document.getElementById('vlN').onclick=function(){go(k+1);};
    li.onclick=function(){lb.classList.toggle('z');};
    im.onerror=function(){big.closest('.vl-doc').classList.add('vl-doc--t');big.closest('.vl-fig').remove();};
    addEventListener('keydown',function(e){if(!lb.classList.contains('on'))return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')go(k-1);if(e.key==='ArrowRight')go(k+1);});}
  /* фільтри: каталог і життя людини */
  var chips=$('.vl-chip'),q=document.getElementById('vlQ'),items=$('[data-g]'),g='',none=document.getElementById('vlNone');
  var norm=function(s){return s.toLowerCase().replace(/[’'ʼ]/g,'').replace(/ґ/g,'г');};
  function flt(){var w=q?norm(q.value).split(/\s+/).filter(Boolean):[],n=0;items.forEach(function(li){var t=li._t||(li._t=norm(li.textContent+' '+(li.dataset.k||'')));var ok=(!g||li.dataset.g===g)&&w.every(function(x){return t.indexOf(x)>-1;});li.hidden=!ok;if(ok)n++;});if(none)none.hidden=n>0;}
  chips.forEach(function(c){c.addEventListener('click',function(){g=c.dataset.f;chips.forEach(function(x){x.setAttribute('aria-pressed',String(x===c));});flt();});});
  if(q)q.addEventListener('input',flt);
})();
