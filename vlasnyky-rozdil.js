/* Розділ «Князі й власники»: шкала часу, пошук, каталог, хроніки, князь Юрій, печатки. */
(function(){
'use strict';
var D=document,$=function(s,r){return Array.prototype.slice.call((r||D).querySelectorAll(s));},id=function(x){return D.getElementById(x);};
var el=function(t,c,h){var e=D.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e;};
var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});};
var norm=function(s){return String(s).toLowerCase().replace(/[’'ʼ`]/g,'').replace(/ґ/g,'г');};
var calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
var MINI='vlasnyky-scans/mini/';
var url=function(u){try{history.replaceState(null,'',u);}catch(e){}};
$('.vr-nav [aria-current]').forEach(function(a){var p=a.parentNode;p.scrollLeft=a.offsetLeft-p.clientWidth/2+a.offsetWidth/2;});
/* слова запиту; коротке слово з закінченням шукаємо й за основою */
function osn(x){return/^\d+$/.test(x)?x:x.slice(0,x.length>6?-2:-1);}
function slova(q){return norm(q).split(/[\s,.;]+/).filter(Boolean);}
function ye(t,w){return w.every(function(x){return t.indexOf(x)>-1||(x.length>4&&t.indexOf(osn(x))>-1);});}
function zbih(l,w){var a=(l||'').split('|').filter(function(n){n=norm(n);return n&&w.some(function(x){return n.indexOf(x)>-1||(x.length>4&&n.indexOf(osn(x))>-1);});});return a.slice(0,2).join('; ');}

/* ── пошук на головній ── */
var q=id('vrQ');
if(q){(function(){
  var box=id('vrQr'),data=null,busy=false,cur=-1;
  function load(){if(data||busy)return;busy=true;fetch('vlasnyky-poshuk.json').then(function(r){return r.json();}).then(function(j){data=j;j.forEach(function(d){d.t=norm([d[0],d[2],d[3]].join(' '));d.f=norm(d.join(' '));});go();}).catch(function(){busy=false;});}
  function close(){box.hidden=true;q.setAttribute('aria-expanded','false');q.removeAttribute('aria-activedescendant');cur=-1;}
  function go(){var w=slova(q.value);if(!data||!w.length)return close();
    var r=data.filter(function(d){return ye(d.f,w);}).map(function(d){return[ye(d.t,w)?0:1,d];}).sort(function(a,b){return a[0]-b[0]||a[1][0]-b[1][0];}),h='';
    r.slice(0,7).forEach(function(x,i){var d=x[1],why=x[0]?[zbih(d[5],w),zbih(d[6],w)].filter(Boolean).join('; '):'';
      h+='<a role="option" id="vrO'+i+'" aria-selected="false" tabindex="-1" href="'+d[1]+'"><span class="vr-a">'+(d[4]?'<img src="'+MINI+d[4]+'" alt="">':'')+'</span><span><time>'+esc(d[2])+'</time>'+esc(d[3])+(why?'<em>Згадано: '+esc(why)+'</em>':'')+'</span></a>';});
    h=r.length?h+'<a class="all" role="option" id="vrO9" aria-selected="false" tabindex="-1" href="vlasnyky-dokumenty.html?q='+encodeURIComponent(q.value.trim())+'">Показати в каталозі всі знайдені, '+r.length+'</a>':'<p>Нічого не знайдено. Спробуйте коротше слово або рік.</p>';
    box.innerHTML=h;box.hidden=false;q.setAttribute('aria-expanded','true');cur=-1;}
  q.addEventListener('focus',function(){load();if(q.value)go();});q.addEventListener('input',function(){load();go();});
  q.addEventListener('keydown',function(e){var o=$('a',box);if(e.key==='Escape'){close();return;}if(box.hidden||!o.length)return;
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();cur=(cur+(e.key==='ArrowDown'?1:-1)+o.length+(cur<0&&e.key==='ArrowUp'?1:0))%o.length;o.forEach(function(a,i){a.setAttribute('aria-selected',String(i===cur));});q.setAttribute('aria-activedescendant',o[cur].id);o[cur].scrollIntoView({block:'nearest'});}
    else if(e.key==='Enter'&&cur>-1){e.preventDefault();location.href=o[cur].href;}});
  D.addEventListener('pointerdown',function(e){if(!e.target.closest('.vr-q'))close();});
  q.form.addEventListener('focusout',function(e){if(e.relatedTarget&&!q.form.contains(e.relatedTarget))close();});
})();}

/* на телефоні довгі переліки згорнуто, відкриваються дотиком */
if(matchMedia('(max-width:760px)').matches)$('details.vr-mf').forEach(function(d,i){d.open=false;});

/* ── каталог ── */
var kg=id('vrKg');
if(kg){(function(){
  var inp=id('vrK'),out=id('vrKn'),rs=id('vrKx'),no=id('vrK0'),li=$('.vr-cat li',kg),kr=kg.querySelector('.vr-kr'),O=JSON.parse(id('vrKo').textContent),f={q:'',e:'',t:'',o:'',v:''},P=new URLSearchParams(location.search);
  Object.keys(f).forEach(function(k){f[k]=P.get(k)||'';});if(f.e&&!kg.querySelector('[data-e="'+f.e+'"]'))f.e='';if(f.o&&!O[f.o])f.o='';
  li.forEach(function(l){l.b=l.querySelector('b');l.s=l.querySelector('.vr-ct>span');l.m=l.querySelector('em');l.h=[l.b.textContent,l.s.textContent];l.t1=norm(l.querySelector('.vr-ct').textContent+' '+l.dataset.y);l.t2=norm(l.t1+' '+l.dataset.p+' '+l.dataset.m);});
  function mk(e,t,w){if(!w.length){if(e.x){e.textContent=t;e.x=0;}return;}var n=t.toLowerCase().replace(/ґ/g,'г'),h='',i=0;while(i<t.length){var k=w.filter(function(x){return x.length>1&&n.substr(i,x.length)===x;})[0];if(k){h+='<mark>'+esc(t.substr(i,k.length))+'</mark>';i+=k.length;}else h+=esc(t[i++]);}e.innerHTML=h;e.x=1;}
  function go(push){var w=slova(f.q),n=0,ce={},ct={},ae=0,at=0;
    li.forEach(function(l){var a=(!w.length||ye(l.t2,w))&&(!f.o||(' '+l.dataset.o+' ').indexOf(' '+f.o+' ')>-1),T=l.dataset.t.split(' '),e=!f.e||l.dataset.e===f.e,t=!f.t||T.indexOf(f.t)>-1;
      if(a&&t){ae++;ce[l.dataset.e]=(ce[l.dataset.e]||0)+1;}if(a&&e){at++;T.forEach(function(x){ct[x]=(ct[x]||0)+1;});}
      var ok=a&&e&&t;l.hidden=!ok;if(ok){n++;mk(l.b,l.h[0],w);mk(l.s,l.h[1],w);var y=w.length&&!ye(l.t1,w)?[zbih(l.dataset.p,w),zbih(l.dataset.m,w)].filter(Boolean).join('; '):'';l.m.hidden=!y;l.m.textContent=y?'Згадано: '+y:'';}});
    $('.vr-st',kg).forEach(function(s){var k=$('li:not([hidden])',s).length;s.hidden=!k;s.querySelector('h2 span').textContent=k;var j=kg.querySelector('.vr-kj a[href="#'+s.id+'"]');j.hidden=!k;j.querySelector('i').textContent=k;});
    $('.vr-fg button',kg).forEach(function(b){var ke='e' in b.dataset,v=ke?b.dataset.e:b.dataset.t,c=ke?(v?ce[v]||0:ae):(v?ct[v]||0:at);b.querySelector('i').textContent=c;b.classList.toggle('nil',!c);b.setAttribute('aria-pressed',String(v===(ke?f.e:f.t)));});
    var any=f.q||f.e||f.t||f.o,nm=[];if(f.o)nm.push(O[f.o]);['e','t'].forEach(function(k){if(f[k])nm.push(kg.querySelector('.vr-fg [data-'+k+'="'+f[k]+'"] span').firstChild.textContent);});
    out.textContent=any?'Знайдено документів: '+n+(nm.length?' ('+nm.join(', ')+')':''):'Усі документи, '+li.length;rs.hidden=!any;no.hidden=n>0;
    kr.classList.toggle('skany',f.v==='skany');$('.vr-kv button',kg).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.v===f.v));});
    var p=new URLSearchParams();Object.keys(f).forEach(function(k){if(f[k])p.set(k,f[k]);});if(push)url((p.toString()?'?'+p:location.pathname)+'');}
  function top(){var y=kr.getBoundingClientRect().top+scrollY-(parseFloat(getComputedStyle(kg.querySelector('.vr-kb')).top)||0);if(scrollY>y)scrollTo(0,y);}
  inp.value=f.q;inp.addEventListener('input',function(){f.q=inp.value.trim();go(true);top();});inp.form.addEventListener('submit',function(e){e.preventDefault();inp.blur();});
  rs.onclick=function(){f.q=f.e=f.t=f.o='';inp.value='';go(true);inp.focus();};
  kg.addEventListener('click',function(e){var b=e.target.closest('.vr-fg button,.vr-kv button');if(!b)return;if('v' in b.dataset)f.v=b.dataset.v;else if('e' in b.dataset)f.e=f.e===b.dataset.e?'':b.dataset.e;else f.t=f.t===b.dataset.t?'':b.dataset.t;go(true);if(!('v' in b.dataset))top();});
  var fb=kg.querySelector('.vr-fl-b');fb.onclick=function(){var o=fb.parentNode.classList.toggle('open');fb.setAttribute('aria-expanded',String(o));};
  go();
})();}

/* ── хроніка: зміст, поступ, згортання частин на телефоні ── */
var art=id('vrArt');
if(art){(function(){
  var toc=art.querySelector('.vr-toc'),tb=toc.querySelector('button'),as=$('a',toc),hs=as.map(function(a){return id(a.getAttribute('href').slice(1));}),lab=tb.querySelector('b'),m=matchMedia('(max-width:760px)'),c=-1,pts=$('.vr-pt',art),folded=false;
  function sync(){var line=tb.offsetParent?toc.getBoundingClientRect().bottom+30:innerHeight*.35,k=0;hs.forEach(function(h,i){if(h.getBoundingClientRect().top<line)k=i;});if(innerHeight+scrollY>=D.documentElement.scrollHeight-4)k=hs.length-1;if(k===c)return;c=k;
    as.forEach(function(a,i){a.classList.toggle('on',i===k);a.classList.toggle('past',i<k);if(i===k)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});lab.textContent=(k+1)+' з '+hs.length+'. '+as[k].textContent;}
  function set(p,o){var b=p.querySelector('.vr-pt-b'),t=p.querySelector('h2 button');if(o)b.removeAttribute('hidden');else{b.setAttribute('hidden','until-found');}t.setAttribute('aria-expanded',String(o));}
  function fold(){if(folded||!m.matches)return;folded=true;var cur=target();pts.forEach(function(p,i){var h=p.querySelector('h2'),b=el('button');b.type='button';b.textContent=h.textContent;h.textContent='';h.appendChild(b);b.onclick=function(){set(p,b.getAttribute('aria-expanded')!=='true');sync();};p.querySelector('.vr-pt-b').addEventListener('beforematch',function(){set(p,true);});set(p,cur?p===cur:i===0);});}
  function unfold(){if(!folded||m.matches)return;folded=false;pts.forEach(function(p){var h=p.querySelector('h2');h.textContent=h.textContent;p.querySelector('.vr-pt-b').removeAttribute('hidden');});}
  function target(){var h=id(decodeURIComponent(location.hash.slice(1)));return h&&h.closest('.vr-pt');}
  function jump(){if(!folded)return;var p=target();if(p){set(p,true);p.querySelector('h2').scrollIntoView();}}
  fold();if(target()&&folded){jump();addEventListener('load',function(){setTimeout(jump,60);});}
  m.addEventListener('change',function(){fold();unfold();c=-1;sync();});addEventListener('hashchange',jump);
  tb.onclick=function(){var o=toc.classList.toggle('open');tb.setAttribute('aria-expanded',String(o));};
  as.forEach(function(a){a.addEventListener('click',function(){toc.classList.remove('open');tb.setAttribute('aria-expanded','false');if(location.hash===a.getAttribute('href'))setTimeout(jump,0);});});
  addEventListener('scroll',sync,{passive:true});addEventListener('resize',sync);sync();
})();}

/* ── князь Юрій: теми ── */
var ev=id('vrEv');
if(ev){var ch=$('.vr-chips button');ch.forEach(function(b){b.onclick=function(){ch.forEach(function(x){x.setAttribute('aria-pressed',String(x===b));});var p='';$('li',ev).forEach(function(l){l.hidden=!!b.dataset.f&&l.dataset.g!==b.dataset.f;if(!l.hidden){var y=l.querySelector('time').textContent;l.classList.toggle('vr-same',y===p);p=y;}});};});}

/* ── печатки: збільшення ── */
$('.vr-zm').forEach(function(b){b.onclick=function(){var lb=el('div','vr-lb','<button type="button">Закрити</button><div><img alt="'+esc(b.querySelector('img').alt)+'" src="'+b.dataset.src+'"></div><p>'+esc(b.parentNode.querySelector('figcaption').textContent)+'</p>');lb.setAttribute('role','dialog');lb.setAttribute('aria-modal','true');lb.setAttribute('aria-label','Збільшене зображення');
  var x=lb.querySelector('button'),k=function(e){if(e.key==='Escape')off();if(e.key==='Tab'){e.preventDefault();x.focus();}},off=function(){lb.remove();D.removeEventListener('keydown',k);D.body.style.overflow='';b.focus();};D.body.appendChild(lb);D.body.style.overflow='hidden';D.addEventListener('keydown',k);x.onclick=off;lb.querySelector('div').onclick=off;x.focus();};});
})();
