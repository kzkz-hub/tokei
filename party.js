/* 記念日（誕生日・結婚記念日など）と、お祝いの画面。時計とカレンダーで共用。
   名前と日付は、この端末の中（localStorage）だけに保存し、外へは送らない。
   古い iPad の Safari でも動くよう、昔ながらの書き方にしている */
var KINEN=(function(){
var BASE=(function(){var s=document.getElementsByTagName('script'),u=s[s.length-1].src;return u.slice(0,u.lastIndexOf('/')+1);})();
var O=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],LEN=[31,29,31,30,31,30,31,31,30,31,30,31];
var KIND={
 birthday:{n:'Birthday',big:['Happy','Birthday'],ms:13600,snd:'birthday'},
 wedding:{n:'Wedding',big:['Happy','Anniversary'],ms:14600,snd:'wedding'},
 other:{n:'Other',big:['Celebrate!'],ms:9000,snd:'fanfare'}
},KEYS=['birthday','wedding','other'];
var COL=['#ff4a4a','#ff9d1f','#ffcb1a','#c3d62e','#5fcb55','#17b890','#3f7bff','#b04dff','#ff5fa2'];
/* 印：ケーキ・指輪・星（24×24） */
var MARK={
 birthday:'<path d="M3 21V14.500C3 12.500 4.500 11.500 6 11.500H18C19.500 11.500 21 12.500 21 14.500V21Z"/><path d="M7 10V6.500H9V10ZM11 10V6.500H13V10ZM15 10V6.500H17V10Z"/><path d="M8 5.500C6.500 4.500 7.500 3 8 1.800C8.500 3 9.500 4.500 8 5.500ZM12 5.500C10.500 4.500 11.500 3 12 1.800C12.500 3 13.500 4.500 12 5.500ZM16 5.500C14.500 4.500 15.500 3 16 1.800C16.500 3 17.500 4.500 16 5.500Z"/>',
 wedding:'<path d="M12 21.500C4 15.500 1.500 12 1.500 8.200C1.500 5 4 2.800 6.800 2.800C9 2.800 11 4 12 6C13 4 15 2.800 17.200 2.800C20 2.800 22.500 5 22.500 8.200C22.500 12 20 15.500 12 21.500Z"/>',
 other:'<path d="M12 1.500L15.200 8.400L22.700 9.300L17.200 14.400L18.600 21.800L12 18.200L5.400 21.800L6.800 14.400L1.300 9.300L8.800 8.400Z"/>'
};
function mark(k,color,style){return '<svg viewBox="0 0 24 24" fill="'+color+'"'+(style?' style="'+style+'"':'')+'>'+MARK[k]+'</svg>';}
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}

/* ---- 保存 ---- */
var mem=[];
function ok(e){return e&&KIND[e.k]&&e.m>=1&&e.m<=12&&e.d>=1&&e.d<=LEN[e.m-1];}
function clean(l){var o=[],i,e;for(i=0;l&&i<l.length&&o.length<60;i++){e=l[i];if(ok(e))o.push({k:e.k,m:+e.m,d:+e.d,y:+e.y||0,n:String(e.n||'').slice(0,24)});}
 o.sort(function(a,b){return a.m*100+a.d-b.m*100-b.d;});return o;}
function list(){try{var s=localStorage.getItem('kinenbi');if(s)return clean(JSON.parse(s));}catch(e){}return mem;}
function store(l){mem=clean(l);try{localStorage.setItem('kinenbi',JSON.stringify(mem));}catch(e){}}
/* その日の記念日。2月29日は、うるう年でなければ2月28日に祝う。登録した年より前は出さない */
function on(d){
 var l=list(),o=[],i,e,y=d.getFullYear(),m=d.getMonth()+1,q=d.getDate(),leap=new Date(y,1,29).getMonth()===1;
 for(i=0;i<l.length;i++){e=l[i];if(e.m===m&&(e.d===q||(m===2&&e.d===29&&q===28&&!leap))&&(!e.y||y>=e.y))o.push({k:e.k,n:e.n,c:e.y?y-e.y:0});}
 o.sort(function(a,b){return KEYS.indexOf(a.k)-KEYS.indexOf(b.k);});
 return o;
}
function th(n){var a=n%100,b=n%10;return n+(a>10&&a<14?'th':b===1?'st':b===2?'nd':b===3?'rd':'th');}
/* 名前と年数の1行 */
function line(e){var a=[];if(e.n)a.push(e.n);if(e.c)a.push(e.k==='birthday'?''+e.c:th(e.c));return a.join('  ');}
function label(e){return e.n||KIND[e.k].n;}

/* ---- 音（開いてから一度タップした端末で鳴る） ---- */
var au={};
function prime(){ /* 画面を押した操作のうちに呼ぶ。登録してある種類の曲を、後で鳴らせる状態にする */
 var l=list(),i;for(i=0;i<l.length;i++)ready(KIND[l[i].k].snd);
}
function ready(n){
 if(au[n])return;
 try{
  var a=new Audio(BASE+'party/'+n+'.mp3?v=1'),q;a.preload='auto';au[n]=a;
  q=a.play(); /* 出だしの無音のうちに止める */
  if(q&&q.then)q.then(function(){if(!a.want){a.pause();a.currentTime=0;}},function(){if(!a.want)au[n]=null;});else a.pause();
 }catch(e){au[n]=null;}
}
function sound(n,fail){
 var a=au[n],q;
 try{
  if(!a)a=au[n]=new Audio(BASE+'party/'+n+'.mp3?v=1');
  a.want=true;try{a.currentTime=0;}catch(e){}
  q=a.play();if(q&&q['catch'])q['catch'](function(){a.want=false;au[n]=null;if(playing&&fail)fail();});
 }catch(e){if(fail)fail();}
}
function hush(){for(var n in au)if(au[n]&&au[n].want){au[n].want=false;try{au[n].pause();}catch(e){}}}

/* ---- お祝いの画面 ---- */
var raf=window.requestAnimationFrame||window.webkitRequestAnimationFrame||function(f){setTimeout(function(){f(new Date().getTime());},33);};
var playing=0,box=null,seq=0;
function css(){
 var e=document.createElement('style');
 e.appendChild(document.createTextNode(
  '@font-face{font-family:PartyHeavy;font-weight:900;src:url('+BASE+'party/heavy.woff) format("woff")}'+
  '#party{position:absolute;top:0;left:0;width:100%;height:100%;overflow:hidden;background:#000;opacity:0;pointer-events:none;font-family:PartyHeavy,-apple-system,"Hiragino Sans","Hiragino Kaku Gothic ProN",sans-serif;font-weight:900;line-height:1;white-space:nowrap;color:#fff}'+
  '#party canvas{position:absolute;top:0;left:0;width:100%;height:100%}'+
  '#party .b{position:absolute;left:0;top:0;-webkit-transform-origin:50% 70%;transform-origin:50% 70%;mix-blend-mode:screen}'+
  '#party .s{position:absolute;left:0;width:100%;text-align:center}'+
  '#kin input,#kin select{-webkit-user-select:text;user-select:text;font-size:17px;color:#fff;background:#222;border:2px solid #222;border-radius:0;min-height:46px;padding:6px 14px;margin:0 8px 8px 0;-webkit-appearance:none;appearance:none;vertical-align:top;box-sizing:border-box;font-family:-apple-system,"Hiragino Sans",sans-serif;font-weight:600}'+
  '#kin input:focus,#kin select:focus{border-color:#fff;outline:none}#kin input::-webkit-input-placeholder{color:#999}'+
  '#kin button{min-height:46px;padding:6px 16px}#kin .go{background:#fff;color:#000;border-color:#fff}'+
  '#kin .row{position:relative;min-height:46px;margin:0 0 8px;padding:0 188px 0 46px;background:#161616}'+
  '#kin .row svg{position:absolute;left:12px;top:12px;width:22px;height:22px}#kin .row p{margin:0;padding:5px 0;font-size:16px;line-height:18px;font-weight:600;font-family:-apple-system,"Hiragino Sans",sans-serif;word-wrap:break-word}#kin .row small{display:block;font-size:13px;color:#aaa;font-weight:400}'+
  '#kin .row div{position:absolute;right:0;top:0}#kin .row button{margin:0 0 0 4px;padding:6px 12px}'+
  '#kin .msg{font-size:14px;color:#bbb;min-height:20px;margin:2px 0 6px;font-weight:400;font-family:-apple-system,"Hiragino Sans",sans-serif;line-height:1.5}#kin h2{clear:both}'));
 document.getElementsByTagName('head')[0].appendChild(e);
}
css();
/* list：on() の結果。opt.sound が真なら曲も流す。opt.fail は音が出せなかったとき */
function party(l,opt){
 if(!l.length)return;opt=opt||{};stop();
 var id=playing=++seq,K=KIND[l[0].k],W=window.innerWidth,H=window.innerHeight,i,j,h='<canvas></canvas>',let_=[],pr;
 box=document.createElement('div');box.id='party';
 var first=$('panel');document.body.insertBefore(box,first||null);
 /* 文字：1行ごとに、幅いっぱいの大きさ */
 var subs=[];for(i=0;i<l.length;i++){var s=line(l[i]);if(s)subs.push(l.length>1&&KIND[l[i].k]!==K?s+'  '+KIND[l[i].k].n:s);}
 var room=W*0.92,fs=[],sum=0,ox=-0.075,c=0;
 pr=document.createElement('span');pr.style.cssText='position:absolute;left:0;top:0;visibility:hidden;font-size:200px';box.appendChild(pr);
 function wid(t){pr.innerHTML='';pr.appendChild(document.createTextNode(t));return pr.getBoundingClientRect().width/200;}
 var ws=[],f0=1e9;
 for(i=0;i<K.big.length;i++){var a=[],t=0;for(j=0;j<K.big[i].length;j++){a.push(wid(K.big[i].charAt(j)));t+=a[j]+(j?ox:0);}ws.push([a,t]);f0=Math.min(f0,room/t);}
 var subN=Math.min(subs.length,3),sf=0;
 if(subN){sf=Math.min(H*0.13,W*0.1);for(i=0;i<subN;i++)sf=Math.min(sf,room/wid(subs[i]));}
 f0=Math.min(f0,(H*0.86-sf*1.35*subN)/(K.big.length*0.98));
 for(i=0;i<K.big.length;i++){fs[i]=Math.min(room/ws[i][1],f0*1.25);sum+=fs[i]*0.95;}
 if(sum+sf*1.35*subN>H*0.88){var q=(H*0.88-sf*1.35*subN)/sum;sum*=q;for(i=0;i<fs.length;i++)fs[i]*=q;}
 var y=(H-sum-sf*1.35*subN)/2;
 for(i=0;i<K.big.length;i++){
  var x=(W-ws[i][1]*fs[i])/2;
  for(j=0;j<K.big[i].length;j++){
   h+='<span class="b" style="font-size:'+fs[i].toFixed(1)+'px;color:'+COL[c%7]+'">'+esc(K.big[i].charAt(j))+'</span>';
   let_.push({x:x,y:y-fs[i]*0.02,f:fs[i]});x+=(ws[i][0][j]+ox)*fs[i];c++;
  }
  y+=fs[i]*0.95;
 }
 for(i=0;i<subN;i++)h+='<div class="s" style="top:'+(y+sf*(0.3+1.3*i)).toFixed(1)+'px;font-size:'+sf.toFixed(1)+'px">'+esc(subs[i])+'</div>';
 box.innerHTML=h;
 var cv=box.querySelector('canvas'),g=cv.getContext('2d'),bs=box.querySelectorAll('.b'),sb=box.querySelectorAll('.s');
 var z=Math.min(1,1100/Math.max(W,H))*(window.devicePixelRatio>1?1.4:1);cv.width=W*z;cv.height=H*z;
 /* 紙ふぶき。結婚記念日はハート、そのほかは星をまぜる */
 var bits=[],N=Math.round(Math.min(110,60+W*0.05)),u=Math.max(9,Math.min(W,H)*0.024);
 for(i=0;i<N;i++)bits.push({x:Math.random()*W,t:Math.random(),v:0.16+Math.random()*0.14,s:u*(0.7+Math.random()*0.7),a:Math.random()*6.3,w:2+Math.random()*4,d:Math.random()*6.3,c:COL[i%COL.length],h:l[0].k!=='birthday'&&i%2});
 function heart(s){g.beginPath();g.moveTo(0,s*0.8);g.bezierCurveTo(-s*1.5,-s*0.3,-s*0.7,-s*1.2,0,-s*0.4);g.bezierCurveTo(s*0.7,-s*1.2,s*1.5,-s*0.3,0,s*0.8);g.fill();}
 function star(s){g.beginPath();for(var i=0;i<10;i++){var r=i%2?s*0.42:s,a=i*Math.PI/5-Math.PI/2;g.lineTo(Math.cos(a)*r,Math.sin(a)*r);}g.fill();}
 function ease(x){x=Math.max(0,Math.min(1,x))-1;return x*x*(2.7*x+1.7)+1;}
 var t0=null,D=K.ms/1000,wed=l[0].k==='wedding';
 function set(e,m){e.style.webkitTransform=m;e.style.transform=m;}
 raf(function f(t){
  if(id!==playing)return;
  if(t0===null)t0=t;var s=(t-t0)/1000,i,b,k;
  if(s>=D){stop();return;}
  box.style.opacity=Math.min(1,s*2.5,(D-s)*1.4).toFixed(3);
  for(i=0;i<bs.length;i++){
   b=let_[i];k=ease((s-0.25-i*0.07)/0.55);
   set(bs[i],'translate('+b.x.toFixed(1)+'px,'+(b.y-Math.max(0,Math.sin(s*4.6-i*0.45))*b.f*0.05*Math.min(1,s/2)).toFixed(1)+'px) scale('+Math.max(0.001,k).toFixed(3)+')');
  }
  for(i=0;i<sb.length;i++)sb[i].style.opacity=Math.max(0,Math.min(1,(s-1.5-i*0.3)*2)).toFixed(2);
  g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);
  for(i=0;i<N;i++){
   b=bits[i];var p=s*b.v-b.t*1.0;if(p<0)continue;p=p%1.0;
   var yy=(p*1.16-0.08)*H,xx=b.x+Math.sin(s*1.3+b.d)*u*2.2,r=b.a+s*b.w*0.5,fl=Math.cos(s*b.w+b.d);
   g.setTransform(z*Math.cos(r),z*Math.sin(r),-z*Math.sin(r)*(b.h?1:fl),z*Math.cos(r)*(b.h?1:fl),xx*z,yy*z);
   g.fillStyle=b.c;if(b.h){if(wed)heart(b.s*0.8);else star(b.s*0.8);}else g.fillRect(-b.s*0.5,-b.s*0.32,b.s,b.s*0.64);
  }
  raf(f);
 });
 if(opt.sound)sound(K.snd,opt.fail);
}
function stop(){playing=0;hush();if(box&&box.parentNode)box.parentNode.removeChild(box);box=null;}

/* ---- 設定（パネルの中に組み立てる） ---- */
function $(i){return document.getElementById(i);}
/* 別の端末へ写すための文字列 */
function code(){var l=list(),o=[],i;for(i=0;i<l.length;i++)o.push([l[i].k.charAt(0),l[i].y||'',l[i].m,l[i].d,l[i].n.replace(/[;,]/g,' ')].join(','));return o.join(';');}
function read(s){var o=[],a=s.split(';'),i,q,K={b:'birthday',w:'wedding',o:'other'};
 for(i=0;i<a.length;i++){q=a[i].replace(/^\s+|\s+$/g,'').split(',');if(q.length>=4&&K[q[0].toLowerCase()])o.push({k:K[q[0].toLowerCase()],y:+q[1]||0,m:+q[2],d:+q[3],n:q[4]||''});}return clean(o);}
/* changed：登録が変わったとき。play(list)：試しに流すとき */
function panel(el,changed,play){
 var kind='birthday',i,h='<h2>Anniversaries</h2><div class="ls"></div><div class="ks">';
 for(i=0;i<3;i++)h+='<button>'+KIND[KEYS[i]].n+'</button>';
 h+='</div><select aria-label="Month">';for(i=0;i<12;i++)h+='<option value="'+(i+1)+'">'+O[i]+'</option>';
 h+='</select><select aria-label="Day"></select><select aria-label="Year"><option value="0">Year (optional)</option>';
 for(i=new Date().getFullYear();i>=1900;i--)h+='<option value="'+i+'">'+i+'</option>';
 h+='</select><input type="text" maxlength="24" placeholder="Name" aria-label="Name" autocomplete="off"><button class="go">Add</button><div class="msg"></div>'+
  '<h2>Copy anniversaries to another device</h2><input type="text" class="cd" aria-label="Code" placeholder="Paste code here" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"><button class="ex">Show code</button><button class="im">Load code</button><div class="msg"></div>';
 el.id='kin';el.innerHTML=h;
 function q(s){return el.querySelector(s);}
 var ks=el.querySelectorAll('.ks button'),se=el.querySelectorAll('select'),nm=q('input'),ms=el.querySelectorAll('.msg'),cd=q('.cd');
 function days(){var v=+se[1].value||1,n=LEN[+se[0].value-1],h='',i;for(i=1;i<=n;i++)h+='<option value="'+i+'">'+i+'</option>';se[1].innerHTML=h;se[1].value=''+Math.min(v,n);}
 function pick(){for(var i=0;i<3;i++)ks[i].className=KEYS[i]===kind?'on':'';}
 for(i=0;i<3;i++)(function(k){ks[i].onclick=function(){kind=k;pick();};})(KEYS[i]);
 function rows(){
  var l=list(),b=q('.ls'),i;b.innerHTML='';
  for(i=0;i<l.length;i++)(function(e,i){
   var r=document.createElement('div');r.className='row';
   r.innerHTML=mark(e.k,'#fff')+'<p>'+esc(label(e))+'<small>'+O[e.m-1]+' '+e.d+(e.y?', '+e.y:'')+(e.n?' · '+KIND[e.k].n:'')+'</small></p><div><button>Play</button><button>Delete</button></div>';
   var a=r.querySelectorAll('button');
   a[0].onclick=function(){var n=new Date(),y=n.getFullYear();if(new Date(y,e.m-1,e.d+1)<=n)y++;play([{k:e.k,n:e.n,c:e.y?Math.max(0,y-e.y):0}]);};
   /* 押しまちがいで消えないよう、2回押して消す */
   a[1].onclick=function(){var t=this;if(t.sure){var m=list();m.splice(i,1);store(m);rows();changed();return;}t.sure=true;t.innerHTML='Sure?';setTimeout(function(){t.sure=false;t.innerHTML='Delete';},3000);};
   b.appendChild(r);
  })(l[i],i);
 }
 se[0].onchange=days;
 q('.go').onclick=function(){
  var e={k:kind,m:+se[0].value,d:+se[1].value,y:+se[2].value,n:nm.value.replace(/^\s+|\s+$/g,'')},l=list();
  l.push(e);store(l);prime();nm.value='';nm.blur();se[2].value='0';ms[0].innerHTML='Added '+esc(label(e))+', '+O[e.m-1]+' '+e.d;rows();changed();
 };
 q('.ex').onclick=function(){if(!list().length){ms[1].innerHTML='Nothing to copy yet';return;}cd.value=code();cd.focus();try{cd.setSelectionRange(0,9999);document.execCommand('copy');}catch(e){}ms[1].innerHTML='Copied. Paste it on the other device, then tap Load code.';};
 q('.im').onclick=function(){
  var a=read(cd.value),l=list(),i,j,n=0;
  for(i=0;i<a.length;i++){for(j=0;j<l.length;j++)if(l[j].k===a[i].k&&l[j].m===a[i].m&&l[j].d===a[i].d&&l[j].n===a[i].n)break;if(j===l.length){l.push(a[i]);n++;}}
  if(!a.length){ms[1].innerHTML='That code could not be read';return;}
  store(l);prime();cd.value='';cd.blur();ms[1].innerHTML=n+' added';rows();changed();
 };
 var n=new Date();se[0].value=''+(n.getMonth()+1);days();se[1].value=''+n.getDate();pick();rows();
 return rows;
}
return {on:on,list:list,label:label,mark:mark,party:party,stop:stop,prime:prime,panel:panel,busy:function(){return !!playing;}};
})();
