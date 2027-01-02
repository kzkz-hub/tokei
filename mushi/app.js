(function(){
var A=document.getElementById('app'),KEY='mushi100',LV=['','やさしい','ふつう','むずかしい'];
var S={ok:{},miss:{},bad:{},snd:1,run:null},P={};
try{var t=JSON.parse(localStorage.getItem(KEY));if(t)for(var k in t)S[k]=t[k];}catch(e){}
try{P=JSON.parse(localStorage.getItem(KEY+'p'))||{};}catch(e){}
function save(){try{localStorage.setItem(KEY,JSON.stringify(S));}catch(e){}}
function saveP(){try{localStorage.setItem(KEY+'p',JSON.stringify(P));}catch(e){}}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function strip(h){return String(h||'').replace(/<[^>]*>/g,'').replace(/&amp;/g,'&').replace(/&quot;/g,'"').replace(/&#0?39;/g,"'").replace(/&nbsp;/g,' ').replace(/\s+/g,' ').replace(/^ | $/g,'');}
function shuf(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),x=a[i];a[i]=a[j];a[j]=x;}return a;}
function name(i){return Q[i][1];}
function pool(l){var r=[];for(var i=0;i<Q.length;i++)if(!l||Q[i][0]===l)r.push(i);return r;}
function missed(){return pool(0).filter(function(i){return S.miss[name(i)];});}
function on(id,f){var e=document.getElementById(id);if(e)e.onclick=f;}

/* photos: Wikipedia lead images, with author and licence */
function api(h,p,cb){
  var x=new XMLHttpRequest(),u='https://'+h+'.wikipedia.org/w/api.php?origin=*&format=json&formatversion=2&action=query&'+p;
  x.open('GET',u);x.timeout=12000;
  x.onload=function(){var d=null;try{d=JSON.parse(x.responseText).query;}catch(e){}cb(d);};
  x.onerror=x.ontimeout=function(){cb(null);};x.send();
}
function find(h,want,cb){ /* want:[[i,[titles]]] */
  var ts=[];want.forEach(function(w){w[1].forEach(function(t){if(ts.indexOf(t)<0)ts.push(t);});});
  if(!ts.length)return cb(true);
  api(h,'prop=pageimages&piprop=thumbnail%7Cname&pithumbsize=960&pilimit=50&redirects=1&titles='+encodeURIComponent(ts.slice(0,50).join('|')),function(q){
    if(!q||!q.pages)return cb(false);
    var mp={},pg={},got={};
    (q.normalized||[]).concat(q.redirects||[]).forEach(function(m){mp[m.from]=m.to;});
    q.pages.forEach(function(p){if(p.thumbnail&&p.pageimage)pg[p.title]=p;});
    want.forEach(function(w){for(var n=0;n<w[1].length;n++){var t=w[1][n],g=0;while(mp[t]&&g++<4)t=mp[t];if(pg[t]){got[w[0]]=pg[t];return;}}});
    var fs=[];for(var i in got){var f='File:'+got[i].pageimage.replace(/_/g,' ');if(fs.indexOf(f)<0)fs.push(f);}
    if(!fs.length)return cb(true);
    api(h,'prop=imageinfo&iiprop=extmetadata%7Curl&iiextmetadatafilter=Artist%7CLicenseShortName%7CLicenseUrl&titles='+encodeURIComponent(fs.join('|')),function(r){
      if(!r||!r.pages)return cb(false);
      var by={};r.pages.forEach(function(p){if(p.imageinfo)by[p.title.replace(/^[^:]*:/,'')]=p.imageinfo[0];});
      for(var i in got){var o=got[i],n=o.pageimage.replace(/_/g,' '),m=by[n];if(!m)continue;var e=m.extmetadata||{};
        P[name(i)]={u:o.thumbnail.source,a:strip(e.Artist&&e.Artist.value).slice(0,120),l:strip(e.LicenseShortName&&e.LicenseShortName.value),k:(e.LicenseUrl&&e.LicenseUrl.value)||'',p:m.descriptionurl};}
      saveP();cb(true);
    });
  });
}
function photos(ids,cb){
  var w=ids.filter(function(i){return !P[name(i)];}).slice(0,12);
  if(!w.length)return cb(true);
  find('ja',w.map(function(i){return[i,Q[i][2]];}),function(a){
    var r=w.filter(function(i){return !P[name(i)];});
    if(!r.length)return cb(true);
    find('en',r.map(function(i){return[i,[Q[i][3]]];}),function(b){cb(a||b);});
  });
}
var keep={};
function preload(i){var p=P[name(i)];if(p&&!keep[i]){keep[i]=new Image();keep[i].referrerPolicy='no-referrer';keep[i].src=p.u;}}

var ac;
function beep(ok){if(!S.snd)return;try{ac=ac||new (window.AudioContext||window.webkitAudioContext)();if(ac.resume)ac.resume();
  (ok?[784,1047]:[196]).forEach(function(f,n){var o=ac.createOscillator(),g=ac.createGain(),t=ac.currentTime+n*.13;o.type=ok?'sine':'triangle';o.frequency.value=f;
  g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.25,t+.02);g.gain.exponentialRampToValueAtTime(.0001,t+.32);o.connect(g);g.connect(ac.destination);o.start(t);o.stop(t+.35);});}catch(e){}}

var tok=0;
function home(){
  tok++;
  var n=pool(0).filter(function(i){return S.ok[name(i)];}).length,m=missed().length,r=S.run,h='';
  h+='<h1>昆虫クイズ<b>100</b></h1><p class="sub">写真を見て、虫の名前を当てよう。'+(n?'<br>これまでに正解した虫：'+n+'種類':'')+'</p>';
  if(r&&r.n<r.ids.length)h+='<button class="card lv big" id="go"><strong>つづきから</strong><span>'+esc(r.t)+'</span><i>'+(r.n+1)+' / '+r.ids.length+'</i></button>';
  for(var l=1;l<4;l++){var p=pool(l);h+='<button class="card lv" id="l'+l+'"><strong>'+LV[l]+'</strong><span>'+p.length+'問の中から10問</span><i>'+p.filter(function(i){return S.ok[name(i)];}).length+' / '+p.length+'</i></button>';}
  h+='<button class="card lv" id="all"><strong>100問ぜんぶ</strong><span>やさしい順。途中でやめても続きからできます</span><i>100問</i></button>';
  h+='<div class="row"><button class="line" id="ms"'+(m?'':' disabled')+'>まちがえた虫（'+m+'）</button><button class="line" id="sn">音：'+(S.snd?'あり':'なし')+'</button></div>';
  h+='<p class="note">写真はWikipediaから読み込むので、インターネット接続が必要です。作者とライセンスは、答えたあとに表示します。</p>';
  A.innerHTML=h;window.scrollTo(0,0);
  on('go',show);
  [1,2,3].forEach(function(l){on('l'+l,function(){
    var p=pool(l),a=shuf(p.filter(function(i){return !S.ok[name(i)];})),b=shuf(p.filter(function(i){return S.ok[name(i)];}));
    start(a.concat(b).slice(0,10),LV[l]);});});
  on('all',function(){start(shuf(pool(1)).concat(shuf(pool(2)),shuf(pool(3))),'100問ぜんぶ');});
  on('ms',function(){start(shuf(missed()).slice(0,10),'まちがえた虫');});
  on('sn',function(){S.snd=S.snd?0:1;save();home();});
}
function start(ids,t){S.run={ids:ids,n:0,s:0,w:[],t:t};save();show();}
function head(){var r=S.run;return'<div class="top"><button id="bk">やめる</button><div>'+(r.n+1)+' / '+r.ids.length+'</div><span class="sc">正解 '+r.s+'</span></div><div class="bar"><i style="width:'+(r.n/r.ids.length*100)+'%"></i></div>';}
function show(){
  var r=S.run,i=r.ids[r.n],q=Q[i],my=++tok,op=shuf(q[4].concat([q[1]]));
  A.innerHTML=head()+'<div class="ph" id="ph"><p>写真を読み込んでいます…</p></div><div class="ask"><h2>この虫の名前は？</h2><button class="hb" id="hb">ヒント</button></div><div id="hi"></div><div class="op" id="op">'+op.map(function(o,n){return'<button id="o'+n+'">'+esc(o)+'</button>';}).join('')+'</div><div id="ex" aria-live="polite"></div>';
  window.scrollTo(0,0);on('bk',home);
  function hint(){document.getElementById('hi').innerHTML='<p class="hint">'+esc(q[5])+'</p>';document.getElementById('hb').style.visibility='hidden';}
  on('hb',hint);
  function none(net){if(my!==tok)return;var ph=document.getElementById('ph');ph.innerHTML='<p>'+(net?'写真を読み込めませんでした。':'この虫は写真が見つかりませんでした。')+'<br>ヒントで答えてください。<br><button class="hb" id="rt" style="margin-top:12px">もう一度読み込む</button></p>';on('rt',pic);if(!ans)hint();}
  function pic(){
    if(S.bad[q[1]])return none(false);
    document.getElementById('ph').innerHTML='<p>写真を読み込んでいます…</p>';
    photos(r.ids.slice(r.n,r.n+10),function(ok){
      if(my!==tok)return;var p=P[q[1]];if(!p)return none(!ok);
      var im=new Image();im.alt='問題の虫の写真';im.referrerPolicy='no-referrer';
      im.onload=function(){if(my!==tok)return;var ph=document.getElementById('ph');ph.innerHTML='';ph.appendChild(im);r.ids.slice(r.n+1,r.n+3).forEach(preload);};
      im.onerror=function(){delete P[q[1]];saveP();none(true);};
      im.src=p.u;if(ans)credit();
    });
  }
  var ans=false;
  function credit(){var p=P[q[1]],c=document.getElementById('cr');if(!c||!p||S.bad[q[1]])return;
    c.innerHTML='写真：'+esc(p.a||'作者は写真のページを参照')+' ／ '+(/^https?:/.test(p.k)?'<a target="_blank" rel="noopener" href="'+esc(p.k)+'">'+esc(p.l||'ライセンス')+'</a>':esc(p.l))+' ／ <a target="_blank" rel="noopener" href="'+esc(p.p)+'">写真のページ</a><br><button id="bd">写真がおかしいので、次から出さない</button>';
    on('bd',function(){S.bad[q[1]]=1;save();c.textContent='次から、この虫は写真なしのヒント問題になります。';});}
  op.forEach(function(o,n){on('o'+n,function(){
    if(ans)return;ans=true;var ok=o===q[1];beep(ok);
    if(ok){r.s++;S.ok[q[1]]=1;if(r.t==='まちがえた虫')delete S.miss[q[1]];}else{r.w.push(i);S.miss[q[1]]=1;}
    op.forEach(function(x,m){document.getElementById('o'+m).className=x===q[1]?'ok':(m===n?'ng':'dim');});
    r.n++;var end=r.n>=r.ids.length;save();
    document.querySelector('.sc').textContent='正解 '+r.s;document.getElementById('hb').style.visibility='hidden';
    document.getElementById('ex').innerHTML='<div class="ex"><button class="next" id="nx">'+(end?'結果を見る':'次の問題')+'</button><div class="card"><h3 class="'+(ok?'g':'r')+'">'+(ok?'正解！ ':'ざんねん。正解は')+esc(q[1])+'</h3><p>'+esc(q[6])+'</p><p class="cr" id="cr"></p></div></div>';
    credit();on('nx',end?result:show);
    var e=document.getElementById('ex');if(e.scrollIntoView)try{e.scrollIntoView({block:'nearest',behavior:'smooth'});}catch(z){}
  });});
  pic();
}
function result(){
  tok++;var r=S.run,t=r.ids.length,c=r.s/t,w=r.w;
  var h='<p class="res">'+r.s+'<small> / '+t+'問 正解</small></p><p class="sub">'+(c===1?'全問正解！お見事です。':c>=.8?'すばらしい！虫博士まであと少し。':c>=.5?'いい調子です。':'まちがえた虫を見直して、もう一度どうぞ。')+'</p>';
  if(w.length)h+='<div class="card"><ul class="ls">'+w.map(function(i){return'<li><b>'+esc(Q[i][1])+'</b><span>'+esc(Q[i][6])+'</span></li>';}).join('')+'</ul></div>';
  h+=(w.length?'<button class="next" id="ag">まちがえた問題をもう一度</button>':'')+'<button class="line" id="hm">最初の画面へ</button>';
  S.run=null;save();A.innerHTML=h;window.scrollTo(0,0);
  on('hm',home);on('ag',function(){start(shuf(w),'まちがえた虫');});
}
home();
})();
