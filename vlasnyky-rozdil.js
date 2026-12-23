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

/* ── шкала ── */
var tl=id('vrTl');
if(tl){(function(){
  var S=JSON.parse(id('vrTd').textContent),V=S.v,Y0=V[0][0],Y1=V[V.length-1][0],mq=matchMedia('(min-width:761px)');
  var by={};S.s.forEach(function(s){by[s.i]=s;});
  var LN={w:'',m:'Половина Марії',a:'Половина Анни'},IN0=function(s,y){return y>=s.a&&(y<s.b||y===Y1&&s.b===Y1);},INT=function(s,y){if(IN0(s,y))return!(s.k==='u'&&y===s.a&&S.s.some(function(q){return q.l===s.l&&q.b===y;}));return y===s.b&&s.k!=='u'&&S.s.some(function(q){return q.l===s.l&&q.a===y&&q.k==='u';});};
  var at=function(y,l){var c=S.s.filter(function(s){return INT(s,y);});return l&&c.filter(function(s){return s.l===l;})[0]||c[0];};
  var frac=function(y){for(var i=1;i<V.length;i++)if(y<=V[i][0]){var a=V[i-1],b=V[i];return(a[1]+(y-a[0])/(b[0]-a[0])*(b[1]-a[1]))/100;}return 1;};
  var yof=function(f){f=Math.max(0,Math.min(1,f))*100;for(var i=1;i<V.length;i++)if(f<=V[i][1]){var a=V[i-1],b=V[i];return a[0]+(f-a[1])/(b[1]-a[1])*(b[0]-a[0]);}return Y1;};
  var clampY=function(y){return Math.max(Y0,Math.min(Y1,Math.round(y)||Y0));};
  var rec=function(i){return id(i)&&id(i).querySelector('.vr-o');};
  var state={y:1184,o:'udil',e:null};
  function hash(){var h=decodeURIComponent(location.hash.slice(1)),m;if(m=/^rik=(\d+)$/.exec(h))return{y:clampY(+m[1]),o:at(clampY(+m[1])).i,r:true};if(by[h])return{y:by[h].a,o:h};if(/^ep-/.test(h)&&id(h))return{e:h.slice(3)};return null;}

  /* телефон: вертикальна шкала */
  var mb=el('div','vr-mb','<label for="vrMy">Рік</label><span class="vr-tb-y"><input id="vrMy" type="number" inputmode="numeric" min="'+Y0+'" max="'+Y1+'" placeholder="1481"></span><output aria-live="polite">Впишіть рік, щоб побачити власника</output>');
  tl.insertBefore(mb,tl.firstChild);
  var my=mb.querySelector('input'),mo=mb.querySelector('output');
  function openRow(i,scroll){var li=id(i);if(!li)return;$('.vr-eps details[open]').forEach(function(d){if(!d.contains(li))d.open=false;});
    var p=li.closest('.vr-ep');p.querySelector('details').open=true;li.querySelector('details').open=true;
    if(scroll)requestAnimationFrame(function(){window.scrollTo({top:li.getBoundingClientRect().top+scrollY-(mb.getBoundingClientRect().height+parseFloat(getComputedStyle(D.documentElement).getPropertyValue('--hdr-h')||68)+8),behavior:calm?'auto':'smooth'});});}
  function mYear(v,sc){v=clampY(v);var c=S.s.filter(function(s){return INT(s,v);});mo.textContent=c.map(function(s){return s.n;}).join(' і ');openRow(c[0].i,sc);if(c[1])id(c[1].i).querySelector('details').open=true;url('#rik='+v);}
  my.addEventListener('change',function(){if(my.value)mYear(+my.value,true);});
  my.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();my.blur();}});
  $('.vr-ow>details').forEach(function(d){d.addEventListener('toggle',function(){if(d.open&&!tl.classList.contains('wide')&&d.dataset.u)url('#'+d.parentNode.id);});d.querySelector('summary').addEventListener('click',function(){d.dataset.u=1;});});

  /* широкий екран */
  var built=false,ui={},view={z:1},W=0,HT=36,HB=27,DD=62,C=214,H=462,DL=362;
  var svgns='http://www.w3.org/2000/svg';
  function build(){built=true;
    var ic=function(p){return'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="'+p+'"/></svg>';};
    var w=el('div','vr-wide');
    w.innerHTML='<div class="vr-w"><div class="vr-tb"><div class="vr-tb-y"><label for="vrY">Рік</label><input id="vrY" type="number" inputmode="numeric" min="'+Y0+'" max="'+Y1+'"></div>'
      +'<div class="vr-tb-b" role="group" aria-label="Масштаб"><button type="button" data-z="-" aria-label="Віддалити">'+ic('M5 12h14')+'</button><button type="button" data-z="+" aria-label="Наблизити">'+ic('M5 12h14M12 5v14')+'</button><button type="button" data-z="0">Уся шкала</button></div>'
      +'<p class="vr-lg"><span><i></i>є документ або літопис</span><span><i class="h"></i>пише лише історик</span><span><i class="u"></i>власник невідомий</span></p></div>'
      +'<div class="vr-epb" role="group" aria-label="Наблизити епоху" data-hscroll>'+S.e.map(function(e){return'<button type="button" data-e="'+e.i+'" aria-pressed="false">'+esc(e.n)+'<small>'+e.y+'</small></button>';}).join('')+'</div></div>'
      +'<div class="vr-vp"><div class="vr-in" style="height:'+H+'px"><div class="axs"></div><svg class="band" width="100%" height="'+H+'" aria-hidden="true"><defs><pattern id="vrH" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="var(--color-bg)"/><path d="M0 0V7" stroke="var(--color-border-hover)" stroke-width="2"/></pattern></defs></svg><div class="own" role="group" aria-label="Власники за роками. Стрілки переходять між власниками, плюс і мінус змінюють масштаб"></div><div class="dcs"></div><div class="vr-cur" style="height:'+(H-6)+'px"><button type="button" role="slider" aria-label="Рік" aria-valuemin="'+Y0+'" aria-valuemax="'+Y1+'"></button></div></div></div>'
      +'<div class="vr-w"><div class="vr-mm"><svg preserveAspectRatio="none" viewBox="0 0 1000 30" aria-hidden="true"></svg><i></i></div></div><div class="vr-pn"><div class="vr-w"><div class="vr-pn-b"></div><div class="vr-pn-c" aria-live="polite"></div></div></div>';
    tl.insertBefore(w,tl.firstChild);
    ui={w:w,vp:w.querySelector('.vr-vp'),inn:w.querySelector('.vr-in'),svg:w.querySelector('svg.band'),ax:w.querySelector('.axs'),own:w.querySelector('.own'),dcs:w.querySelector('.dcs'),cur:w.querySelector('.vr-cur'),kn:w.querySelector('.vr-cur button'),yr:w.querySelector('#vrY'),mm:w.querySelector('.vr-mm'),mi:w.querySelector('.vr-mm i'),pb:w.querySelector('.vr-pn-b'),pc:w.querySelector('.vr-pn-c'),eb:$('.vr-epb button',w)};
    S.s.forEach(function(s){
      s.p=D.createElementNS(svgns,'path');s.p.setAttribute('class','vr-bs '+s.k+' '+s.l);ui.svg.appendChild(s.p);
      var b=s.el=el('button','vr-g '+(s.k==='u'?'u':''));b.type='button';b.dataset.i=s.i;b.dataset.l=s.l;b.tabIndex=-1;b.setAttribute('aria-label',(LN[s.l]?LN[s.l]+', ':'')+s.t+', '+s.y);ui.own.appendChild(b);
      b.addEventListener('mouseenter',function(){s.p.classList.add('hov');tip(b,'<time>'+esc(s.y)+(LN[s.l]?', '+LN[s.l].toLowerCase():'')+'</time><b>'+esc(s.t)+'</b>'+esc(s.v));});
      b.addEventListener('mouseleave',function(){s.p.classList.remove('hov');untip();});
      b.addEventListener('click',function(){if(!moved)pick(s.i);});});
    S.p.forEach(function(p,k){var b=el('button','vr-p','<span>'+esc(p[1])+', '+p[0]+'</span>');b.type='button';b.tabIndex=-1;b.setAttribute('aria-label',p[0]+', '+p[1]);p.el=b;ui.own.appendChild(b);b.addEventListener('click',function(){if(!moved){pick(p[2],p[0]);}});});
    S.d.forEach(function(d){var a=el('a','vr-dc-i');a.href=d[1];a.tabIndex=-1;a.setAttribute('aria-hidden','true');a.draggable=false;d.el=a;ui.dcs.appendChild(a);
      a.addEventListener('mouseenter',function(){tip(a,'<time>'+esc(d[2])+'</time><b>'+esc(d[3])+'</b>');});a.addEventListener('mouseleave',untip);
      a.addEventListener('click',function(e){if(moved)e.preventDefault();});});
    ui.hb=el('div','vr-hb','<div style="height:22px;margin-bottom:5px"><span class="vr-ha m">Половина Марії</span></div><div style="height:22px"><span class="vr-ha a">Половина Анни</span></div>');ui.own.appendChild(ui.hb);
    ui.tip=el('div','vr-tip');ui.tip.hidden=true;w.appendChild(ui.tip);w.style.position='relative';
    mini();events();}
  function tip(a,h){if(drag||!matchMedia('(hover:hover)').matches)return;ui.tip.innerHTML=h;ui.tip.hidden=false;var r=a.getBoundingClientRect(),o=ui.w.getBoundingClientRect(),x=Math.max(8,Math.min(o.width-298,Math.max(r.left,0)-o.left+Math.min(r.width,o.width)/2-145)),y=r.top-o.top-ui.tip.offsetHeight-10;ui.tip.style.left=x+'px';ui.tip.style.top=(r.top-ui.tip.offsetHeight<130?r.bottom-o.top+10:y)+'px';}
  function untip(){ui.tip.hidden=true;}
  function PAD(){return Math.max(32,(innerWidth-1320)/2+32);}
  function X(y){return ui.pad+frac(y)*W;}
  var XS=1558,XE=1674;
  function edge(s,x){if(s.l==='w')return[C-HT,C+HT];
    var a=X(XS),b=X(XE),T=Math.min(62,W*.05),t=Math.max(0,Math.min(1,Math.min(x-a,b-x)/T));t=t*t*(3-2*t);
    var o=HT+(DD+HB-HT)*t,i=(DD-HB)*t;return s.l==='m'?[C-o,C-i]:[C+i,C+o];}
  function path(s){var a=X(s.a)+.75,b=X(s.b)-.75;if(s.l!=='w'&&s.b>=1673)b=X(XE)-.75;if(b<a+1)b=a+1;var n=s.l==='w'?1:Math.max(4,Math.min(40,Math.ceil((b-a)/4))),u=[],d=[];
    if(s.l!=='w'){var T=Math.min(62,W*.05);n=0;var xs=[a],q=X(XE)-T;for(var x=a+3;x<b;x+=(x<X(XS)+T||x>X(XE)-T)?3:24)xs.push(x);xs.push(b);if(q>a&&q<b){xs.push(q);xs.sort(function(m,n){return m-n;});}xs.forEach(function(x){var e=edge(s,x);u.push(x.toFixed(1)+' '+e[0].toFixed(1));d.unshift(x.toFixed(1)+' '+e[1].toFixed(1));});}
    else{u=[a.toFixed(1)+' '+(C-HT),b.toFixed(1)+' '+(C-HT)];d=[b.toFixed(1)+' '+(C+HT),a.toFixed(1)+' '+(C+HT)];}
    return'M'+u.join('L')+'L'+d.join('L')+'Z';}
  var cv=D.createElement('canvas').getContext('2d');
  function tw(t,f){cv.font=f;return cv.measureText(t).width;}
  var F1='600 18px "Cormorant Garamond",Georgia,serif',F2='600 17px "Cormorant Garamond",Georgia,serif',FB='600 14.1px Manrope,sans-serif',FS='500 12.8px Manrope,sans-serif';
  function fits(t,w,h,small){var words=t.split(' '),L=1,cw=0,mx=0;words.forEach(function(x){var k=tw(x,F1);mx=Math.max(mx,k);if(cw&&cw+4+k>w){L++;cw=k;}else cw+=(cw?4:0)+k;});return mx<=w&&L*19+(small?16:0)<=h;}
  function render(){
    ui.pad=PAD();var base=Math.max(1000,innerWidth-2*ui.pad);W=base*view.z;ui.inn.style.width=(W+2*ui.pad)+'px';
    /* вісь */
    var pxy=W*.33/116,steps=view.z>7?10:view.z>2.6?25:view.z>1.5?50:100,ax='',yrs=[1005,1100,1184,1300,1400,1450,1500,1558,1600,1674,1700,1750,1780,1800,1850,1900,1939];
    if(view.z>1.5){yrs=[1005];for(var y=Math.ceil(1010/steps)*steps;y<Y1;y+=steps)yrs.push(y);yrs.push(Y1);}
    var lx=-99;yrs.forEach(function(y){var x=X(y),last=y===Y1;if(!last&&(x-lx<46||X(Y1)-x<46))return;lx=x;ax+='<div class="vr-ax'+(last?' l':'')+'" style="left:'+x.toFixed(1)+'px"><b>'+y+'</b></div>';});ui.ax.innerHTML=ax;
    /* власники */
    var tiers={},put=function(key,x0,x1){var t=tiers[key]||(tiers[key]=[]);if(t.some(function(q){return x0<q[1]+8&&x1>q[0]-8;}))return false;t.push([x0,x1]);return true;};
    S.s.forEach(function(s){var a=X(s.a),b=X(s.b),w=b-a,br=s.l!=='w',top=br?(s.l==='m'?C-DD-HB:C+DD-HB):C-HT,h=br?2*HB:2*HT,g=s.el;
      s.p.setAttribute('d',path(s));g.style.cssText='left:'+a.toFixed(1)+'px;width:'+Math.max(w,5).toFixed(1)+'px;top:'+top+'px;height:'+h+'px';
      var iw=w-14-(br&&(s.a===XS||s.b>=1673)?26:0),big=iw>58&&fits(s.n,iw,h-6,true),n=big||fits(s.n,iw,h-4)?s.n:fits(s.c,iw,h-4)?s.c:'';
      if(n){var yy=(big||fits(n,iw,h-4,true))&&tw(s.y,FS)<iw?'<small>'+esc(s.y)+'</small>':'';var ofs=w>innerWidth*.8;g.innerHTML='<span class="in"'+(br&&s.a===XS?' style="padding-left:32px"':br&&s.b>=1673?' style="padding-right:36px"':'')+'><span'+(ofs?' style="position:sticky;left:40vw"':'')+'>'+esc(n)+'</span>'+yy+'</span>';if(ofs){g.firstChild.style.alignItems='flex-start';g.firstChild.style.overflow='visible';if(yy)g.firstChild.lastChild.style.cssText='position:sticky;left:40vw';}return;}
      var tx=s.k==='u'&&w<14?s.n:(tw(s.n,F2)<120||view.z>1.7?s.n:s.c),fw=tw(tx,F2)+10,mid=a+w/2,done=false;
      var opts=br?(s.l==='m'?[['up',1],['up',2]]:[['dn',1],['dn',2]]):[['up',1],['dn',1],['up',2],['dn',2],['up',3],['dn',3],['up',4],['dn',4]];
      g.innerHTML='';for(var k=0;k<opts.length&&!done;k++)for(var side=0;side<2&&!done;side++){
        var dir=opts[k][0],lv=opts[k][1],x0=side?mid-fw:mid,x1=x0+fw;if(x0<4||x1>W+2*ui.pad-4)continue;
        var ty=dir==='up'?(C-DD-HB-6-lv*21+(br?0:42)):(C+DD+HB+6+(lv-1)*21-(br?0:42));
        if(!br&&lv<3&&x1>X(XS)-8&&x0<X(XE)+8)continue;
        if(!put(dir+Math.round(ty),x0,x1))continue;done=true;
        var hh=dir==='up'?top-ty-4:ty-(top+h)+16;
        g.innerHTML='<span class="fl '+dir+(side?' r':'')+'" style="'+(side?'right':'left')+':'+(Math.max(w,5)/2).toFixed(1)+'px;top:'+(ty-top)+'px;--h:'+hh+'px"><i>'+esc(tx)+'</i></span>';}
    });
    var a=X(XS)+Math.min(62,W*.05)+6;ui.hb.style.cssText='left:'+a+'px;width:'+Math.max(0,X(XE)-a-60)+'px;top:'+(C-24)+'px';
    /* події */
    var ev=[[],[]];S.p.slice().sort(function(a,b){return a[3]-b[3]||a[0]-b[0];}).forEach(function(p){var x=X(p[0]),t=p[1]+', '+p[0],w=tw(t,FB)+18,b=p.el,ok=false;b.className='vr-p';
      for(var r=0;r<2&&!ok;r++)for(var side=0;side<2&&!ok;side++){var x0=side?x-w:x-6,x1=side?x+6:x+w;if(x0<4||x1>W+2*ui.pad-4)continue;if(ev[r].some(function(q){return x0<q[1]+6&&x1>q[0]-6;}))continue;ev[r].push([x0,x1]);ok=true;
        if(side)b.classList.add('r');b.style.cssText=(side?'right:'+(W+2*ui.pad-x).toFixed(1)+'px':'left:'+x.toFixed(1)+'px')+';top:'+(24+r*22)+'px;--h:'+(C-HT-24-r*22-17-(p[0]>1558&&p[0]<1674?DD-9:0))+'px';}
      if(!ok){b.className='vr-p min';b.style.cssText='left:'+x.toFixed(1)+'px;top:46px;--h:0px';}});
    /* документи */
    var sz=view.z<1.9?[7,9,8]:view.z<4.2?[24,31,3]:[38,49,2],rows=[];for(var i=0;i<sz[2];i++)rows.push(-99);
    S.d.forEach(function(d){var x=X(d[0]),r=-1;for(var i=0;i<rows.length;i++)if(rows[i]<=x){r=i;break;}if(r<0){r=rows.indexOf(Math.min.apply(null,rows));x=rows[r];}rows[r]=x+sz[0]+3;d.x=x;
      d.el.style.left=x.toFixed(1)+'px';d.el.style.top=(DL+r*(sz[1]+3))+'px';d.el.style.width=sz[0]+'px';d.el.style.height=sz[1]+'px';});
    cursor();thumbs();}
  function thumbs(){var l=ui.vp.scrollLeft-200,r=l+innerWidth+400,on=view.z>=1.9;S.d.forEach(function(d){if(d[4]&&on&&d.x>l&&d.x<r){if(!d.im){d.im=1;d.el.style.backgroundImage='url("'+MINI+d[4]+'")';}}});
    var f=ui.vp.clientWidth/ui.inn.offsetWidth;ui.mm.classList.toggle('full',f>.995);var k=ui.mm.clientWidth/ui.inn.offsetWidth;ui.mi.style.left=ui.vp.scrollLeft*k+'px';ui.mi.style.width=Math.max(24,f*ui.mm.clientWidth)+'px';}
  function mini(){var g='',col={w:['var(--vr-w)',5,20],m:['var(--vr-m)',3,10],a:['var(--vr-a)',17,10]};S.s.forEach(function(s){var c=col[s.l],x=frac(s.a)*1000,w=(frac(s.b)-frac(s.a))*1000-1;g+='<rect x="'+x+'" y="'+c[1]+'" width="'+w+'" height="'+c[2]+'" fill="'+(s.k==='u'?'var(--color-bg-secondary)':c[0])+'"/>';});ui.mm.querySelector('svg').innerHTML=g;}
  function cursor(){var x=X(state.y);ui.cur.style.left=x+'px';ui.kn.textContent=state.y;ui.kn.setAttribute('aria-valuenow',state.y);var c=S.s.filter(function(s){return INT(s,state.y);});ui.kn.setAttribute('aria-valuetext',state.y+': '+c.map(function(s){return s.t;}).join('; '));ui.kn.style.marginLeft=(-31+Math.max(0,31-x)-Math.max(0,x+31-W-2*ui.pad))+'px';if(D.activeElement!==ui.yr)ui.yr.value=state.y;
    S.d.forEach(function(d){d.el.classList.toggle('on',d[0]===state.y);});}
  var anim=0;
  function zoom(z,y,fx,now){z=Math.max(1,Math.min(16,z));cancelAnimationFrame(anim);var z0=view.z,x0=ui.vp.scrollLeft,t0=performance.now();
    var end=function(z){return frac(y)*Math.max(1000,innerWidth-2*PAD())*z+PAD()-fx;};
    function st(k){view.z=z0*Math.pow(z/z0,k);render();ui.vp.scrollLeft=k===1?end(z):x0+(end(z)-x0)*(z===z0?k:(view.z-z0)/(z-z0));}
    if(calm||now){st(1);zb();return;}
    (function f(t){var k=Math.max(0,Math.min(1,(t-t0)/420));k=1-Math.pow(1-k,3);st(k);if(k<1)anim=requestAnimationFrame(f);else zb();})(t0);}
  function zb(){$('.vr-tb-b [data-z]',ui.w).forEach(function(b){var d=b.dataset.z;b.disabled=d==='+'?view.z>=16:view.z<=1.001;});thumbs();}
  function zoomTo(a,b,now){var base=Math.max(1000,innerWidth-2*PAD()),w=(frac(b)-frac(a))*base,z=Math.min(12,(innerWidth-2*PAD()-20)/w);zoom(z,a,PAD()+10,now);}
  function reveal(s){var a=X(s.a),b=X(s.b),l=ui.vp.scrollLeft,w=ui.vp.clientWidth;if(b<l+90||a>l+w-90)ui.vp.scrollTo({left:(a+b)/2-w/2,behavior:calm?'auto':'smooth'});}
  function marks(){S.s.forEach(function(s){var on=!state.e&&INT(s,state.y)&&(s.i===state.o||s.l!=='w');on=!state.e&&s.i===state.o;s.p.classList.toggle('on',on);s.el.setAttribute('aria-pressed',String(on));s.el.tabIndex=s.i===state.o?0:-1;});
    ui.eb.forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.e===state.e));});}
  function panel(focusYear){
    var c=S.s.filter(function(s){return INT(s,state.y);}),src=state.e?id('ep-'+state.e).querySelector('.vr-o'):rec(state.o),b='';
    var bn=src.cloneNode(true),dd=bn.querySelector('.vr-o-d');$('img',bn).forEach(function(i){i.loading='eager';i.decoding='sync';});
    if(dd&&!state.e){var li=$('li',dd);li.forEach(function(l){if(+l.dataset.y===state.y&&focusYear)l.classList.add('on');});
      if(li.length>6){dd.classList.add('cut');var m=el('button','vr-more','Показати всі документи, '+li.length);m.type='button';m.onclick=function(){dd.classList.remove('cut');m.remove();};dd.appendChild(m);}}
    ui.pc.innerHTML='';ui.pc.appendChild(bn);
    if(state.e)b='<p>Епоха. Виберіть власника на шкалі, щоб побачити його документи.</p>';
    else{if(c.length>1)b+='<div class="vr-hv" role="group" aria-label="Обидві половини того року">'+c.map(function(s){return'<button type="button" class="'+s.l+'" data-o="'+s.i+'" aria-pressed="'+(s.i===state.o)+'"><small>'+LN[s.l]+'</small>'+esc(s.n)+'</button>';}).join('')+'</div>';
      var ds=S.d.filter(function(d){return d[0]===state.y;}),nx;
      if(ds.length)b+='<p><b>'+state.y+'</b> '+(ds.length>1?'документів цього року: ':'документ цього року: ')+(ds.length>1?ds.length+', перший ':'')+'<a href="'+ds[0][1]+'">'+esc(ds[0][3])+'</a></p>';
      else{nx=S.d.reduce(function(a,d){return Math.abs(d[0]-state.y)<Math.abs(a[0]-state.y)?d:a;});b+='<p><b>'+state.y+'</b> найближчий документ: '+esc(nx[2])+', <a href="'+nx[1]+'">'+esc(nx[3])+'</a></p>';}}
    b+='<div class="vr-tb-b" role="group" aria-label="Гортати власників"><button type="button" data-n="-1">Попередній власник</button><button type="button" data-n="1">Наступний власник</button></div>';
    ui.pb.innerHTML=b;}
  function pick(i,y,keep){var s=by[i];state.o=i;state.e=null;state.y=y!=null?y:INT(s,state.y)?state.y:s.a;cursor();marks();panel(y!=null);reveal(s);if(!keep)url(y!=null?'#rik='+y:'#'+i);}
  function year(y,done){y=clampY(y);var s=at(y,by[state.o].l);state.y=y;var ch=s.i!==state.o||state.e;state.o=s.i;state.e=null;cursor();if(ch)marks();panel(true);if(done)url('#rik='+y);}
  function epoch(e,now){var x=S.e.filter(function(q){return q.i===e;})[0];state.e=e;state.y=Math.max(state.y,x.a);if(state.y>=x.b)state.y=x.a;state.o=at(state.y,by[state.o].l).i;marks();panel();zoomTo(x.a,x.b,now);url('#ep-'+e);}
  function near(d){var o=S.s.slice().sort(function(a,b){return a.a-b.a||(a.l==='m'?-1:1);}),s=by[state.o],l=o.filter(function(q){return d>0?q.a>=s.b-1&&q!==s:q.b<=s.a+1&&q!==s;}),t=l.filter(function(q){return q.l===s.l||q.l==='w'||s.l==='w';});l=t.length?t:l;return d>0?l[0]:l[l.length-1];}
  var drag=null,moved=false;
  function events(){
    var vp=ui.vp;
    vp.addEventListener('pointerdown',function(e){if(e.target.closest('.vr-cur')||e.button)return;moved=false;if(e.pointerType==='mouse')drag={x:e.clientX,l:vp.scrollLeft};});
    addEventListener('pointermove',function(e){if(!drag)return;var d=e.clientX-drag.x;if(Math.abs(d)>4&&!moved){moved=true;vp.classList.add('drag');untip();}if(moved)vp.scrollLeft=drag.l-d;});
    addEventListener('pointerup',function(){if(!drag)return;drag=null;vp.classList.remove('drag');setTimeout(function(){moved=false;},0);});
    vp.addEventListener('click',function(e){if(moved||e.target.closest('button,a'))return;year(yof((e.clientX-vp.getBoundingClientRect().left+vp.scrollLeft-ui.pad)/W),true);});
    vp.addEventListener('dblclick',function(e){if(e.target.closest('a'))return;var x=e.clientX-vp.getBoundingClientRect().left;zoom(view.z*2,yof((x+vp.scrollLeft-ui.pad)/W),x);});
    vp.addEventListener('dragstart',function(e){e.preventDefault();});
    vp.addEventListener('scroll',function(){thumbs();untip();},{passive:true});
    vp.addEventListener('wheel',function(e){if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();var x=e.clientX-vp.getBoundingClientRect().left;zoom(view.z*Math.exp(-e.deltaY*.006),yof((x+vp.scrollLeft-ui.pad)/W),x,true);},{passive:false});
    /* повзунок року */
    var kd=false;ui.kn.addEventListener('pointerdown',function(e){kd=true;ui.kn.setPointerCapture(e.pointerId);e.stopPropagation();});
    ui.kn.addEventListener('pointermove',function(e){if(!kd)return;var r=vp.getBoundingClientRect();if(e.clientX>r.right-40)vp.scrollLeft+=12;if(e.clientX<r.left+40)vp.scrollLeft-=12;var y=clampY(yof((e.clientX-r.left+vp.scrollLeft-ui.pad)/W));if(y!==state.y)year(y);});
    ['pointerup','pointercancel'].forEach(function(n){ui.kn.addEventListener(n,function(){if(kd){kd=false;url('#rik='+state.y);}});});
    ui.kn.addEventListener('keydown',function(e){var k={ArrowLeft:-1,ArrowDown:-1,ArrowRight:1,ArrowUp:1,PageDown:-10,PageUp:10}[e.key],y=e.key==='Home'?Y0:e.key==='End'?Y1:k?state.y+k:null;if(y===null)return;e.preventDefault();e.stopPropagation();year(y,true);reveal({a:state.y,b:state.y});});
    ui.yr.addEventListener('input',function(){var v=+ui.yr.value;if(v>=Y0&&v<=Y1){year(v,true);reveal({a:v,b:v});}});
    ui.yr.addEventListener('blur',function(){ui.yr.value=state.y;});
    function mid(d){var c=X(state.y)-vp.scrollLeft,x=c>0&&c<vp.clientWidth?c:vp.clientWidth/2;if(d==='0')zoom(1,Y0,ui.pad);else zoom(view.z*(d==='+'?1.8:1/1.8),yof((x+vp.scrollLeft-ui.pad)/W),x);}
    ui.w.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;if(b.dataset.z)mid(b.dataset.z);else if(b.dataset.e)epoch(b.dataset.e);else if(b.dataset.o)pick(b.dataset.o,state.y);else if(b.dataset.n){var s=near(+b.dataset.n);if(s){pick(s.i);$('[data-n="'+b.dataset.n+'"]',ui.pb)[0].focus();}}});
    ui.own.addEventListener('keydown',function(e){var s=by[state.o],t;if(e.key==='+'||e.key==='='){mid('+');return;}if(e.key==='-'){mid('-');return;}if(e.key==='0'){mid('0');return;}
      if(e.key==='ArrowRight')t=near(1);else if(e.key==='ArrowLeft')t=near(-1);else if(e.key==='Home')t=S.s[0];else if(e.key==='End')t=by.vitold;
      else if((e.key==='ArrowUp'||e.key==='ArrowDown')&&s.l!=='w')t=S.s.filter(function(q){return q.l===(e.key==='ArrowUp'?'m':'a')&&INT(q,state.y);})[0];else return;
      e.preventDefault();if(t){pick(t.i);t.el.focus({preventScroll:true});}});
    var md=false,mg=0,mv=function(e){var r=ui.mm.getBoundingClientRect();vp.scrollLeft=(e.clientX-r.left-mg)/r.width*ui.inn.offsetWidth;};
    ui.mm.addEventListener('pointerdown',function(e){md=true;ui.mm.setPointerCapture(e.pointerId);var r=ui.mi.getBoundingClientRect();mg=e.target===ui.mi?e.clientX-r.left:r.width/2;mv(e);});
    ui.mm.addEventListener('pointermove',function(e){if(md)mv(e);});['pointerup','pointercancel'].forEach(function(n){ui.mm.addEventListener(n,function(){md=false;});});}
  function apply(h,first){
    if(h&&h.e){if(tl.classList.contains('wide'))epoch(h.e,first);else id('ep-'+h.e).querySelector('details').open=true;}
    else if(h){if(tl.classList.contains('wide')){if(h.r)year(h.y);else pick(h.o,null,true);}else if(h.r){my.value=h.y;mYear(h.y,true);}else openRow(h.o,true);}
    if(h&&tl.classList.contains('wide')){var g=function(){tl.scrollIntoView();};g();if(first)addEventListener('load',function(){setTimeout(g,60);});}}
  function mode(){var w=mq.matches;tl.classList.toggle('wide',w);if(!w)return;if(!built)build();render();marks();panel();zb();}
  mode();apply(hash(),true);
  mq.addEventListener('change',mode);var lw=innerWidth;addEventListener('resize',function(){if(innerWidth===lw)return;lw=innerWidth;if(tl.classList.contains('wide'))render();});
  if(D.fonts&&D.fonts.ready)D.fonts.ready.then(function(){if(tl.classList.contains('wide'))render();});
  addEventListener('hashchange',function(){apply(hash());});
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
