(function(){
  var $=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));};
  /* стрічка: на широкому екрані опис праворуч, на телефоні — під натиснутим рядком */
  var bs=$('.vl-b'),panel=document.getElementById('vlPanel');
  function pick(b,hash){bs.forEach(function(x){var on=x===b;x.setAttribute('aria-pressed',String(on));document.getElementById(x.getAttribute('aria-controls')).classList.toggle('on',on);});
    if(panel)panel.innerHTML=document.getElementById(b.getAttribute('aria-controls')).innerHTML;
    if(hash)try{history.replaceState(null,'','#'+b.dataset.id);}catch(e){}}
  bs.forEach(function(b){b.addEventListener('click',function(){pick(b,true);});});
  if(bs.length){var h=location.hash.slice(1),f=bs.filter(function(b){return b.dataset.id===h;})[0];pick(f||bs.filter(function(b){return b.dataset.id==='yurii';})[0]||bs[0]);if(f)f.scrollIntoView({block:'center'});}
  /* шкала років */
  var sd=document.getElementById('vlSd');
  if(sd){var S=JSON.parse(sd.textContent),st=document.getElementById('vlSt'),yr=document.getElementById('vlYr'),so=document.getElementById('vlSo'),sc=document.getElementById('vlSc'),gs=$('.vl-g',st),Y=1661;
    var px=function(y){for(var i=1;i<S.v.length;i++)if(y<=S.v[i][0]){var a=S.v[i-1],b=S.v[i];return a[1]+(y-a[0])/(b[0]-a[0])*(b[1]-a[1]);}return 100;};
    var ry=function(p){for(var i=1;i<S.v.length;i++)if(p<=S.v[i][1]){var a=S.v[i-1],b=S.v[i];return Math.round(a[0]+(p-a[1])/(b[1]-a[1])*(b[0]-a[0]));}return 1939;};
    var mk=function(t,x,p){var e=document.createElement(t);if(x)e.textContent=x;if(p)p.appendChild(e);return e;};
    var LN={w:'',m:'Половина Марії, ',a:'Половина Анни, '};
    var set=function(y,keep){Y=Math.max(1184,Math.min(1939,y));if(!keep)yr.value=Y;sc.style.left=px(Y)+'%';
      var cur=S.s.filter(function(s){return Y>=s[0]&&(Y<s[1]||Y===1939&&s[1]===1939);});
      gs.forEach(function(g){g.classList.toggle('on',cur.indexOf(S.s[+g.dataset.i])>-1);});
      st.setAttribute('aria-valuenow',Y);st.setAttribute('aria-valuetext',Y+': '+cur.map(function(s){return LN[s[2]]+s[5];}).join('; '));
      so.textContent='';cur.forEach(function(s){var d=mk('div','',so);if(s[2]==='w')d.className='w';mk('small',LN[s[2]]+s[4],d);mk('b',s[5],d);var a=mk('a','Докладніше',d);a.href='#'+s[3];a.onclick=function(e){e.preventDefault();var b=bs.filter(function(x){return x.dataset.id===s[3];})[0];pick(b,true);b.scrollIntoView({block:'center'});b.focus({preventScroll:true});};});
      var ds=S.d.filter(function(d){return d[0]===Y;}),p=mk('p','',so);
      if(ds.length){mk('span',ds.length>1?'Документи цього року:':'Документ цього року:',p);ds.slice(0,3).forEach(function(d){var a=mk('a',d[2]+'. '+d[3],p);a.href=d[1];});if(ds.length>3){var m=mk('a','Усі документи',p);m.href='vlasnyky-dokumenty.html';}}
      else{var n=S.d.reduce(function(a,d){return Math.abs(d[0]-Y)<Math.abs(a[0]-Y)?d:a;});mk('span','Найближчий за часом документ:',p);var a=mk('a',n[2]+'. '+n[3],p);a.href=n[1];}};
    var ev=function(e){var r=st.getBoundingClientRect();set(ry(Math.max(0,Math.min(100,(e.clientX-r.left)/r.width*100))));},dn=false;
    st.addEventListener('pointerdown',function(e){dn=true;try{st.setPointerCapture(e.pointerId);}catch(x){}ev(e);});
    st.addEventListener('pointermove',function(e){if(dn)ev(e);});
    ['pointerup','pointercancel'].forEach(function(n){st.addEventListener(n,function(){dn=false;});});
    st.addEventListener('keydown',function(e){var k={ArrowLeft:-1,ArrowDown:-1,ArrowRight:1,ArrowUp:1,PageDown:-10,PageUp:10}[e.key];if(e.key==='Home')set(1184);else if(e.key==='End')set(1939);else if(k)set(Y+k);else return;e.preventDefault();});
    yr.addEventListener('input',function(){var v=+yr.value;if(v>=1184&&v<=1939)set(v,true);});yr.addEventListener('change',function(){set(Math.round(+yr.value)||Y);});
    document.getElementById('vlDp').onclick=function(){var a=S.d.filter(function(d){return d[0]<Y;});if(a.length)set(a[a.length-1][0]);};
    document.getElementById('vlDn').onclick=function(){var a=S.d.filter(function(d){return d[0]>Y;});if(a.length)set(a[0][0]);};
    set(1661);}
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
