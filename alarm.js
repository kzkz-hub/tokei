/* アラーム。動物・昆虫・建設機械の時計で共用。
   時刻はこの端末の中（localStorage）だけに保存する。画面を開いたままの端末で鳴る。
   古い iPad の Safari でも動くよう、昔ながらの書き方にしている */
var ALARM=(function(){
var BASE=(function(){var s=document.getElementsByTagName('script'),u=s[s.length-1].src;return u.slice(0,u.lastIndexOf('/')+1);})();
var DAY=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],ORDER=[1,2,3,4,5,6,0];
var SND=[['beep','Beep'],['bell','Bell'],['gentle','Gentle']];
var RING=600000,LATE=600000,SNOOZE=300000,MAX=10;
var BELL='<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C11.200 2 10.500 2.700 10.500 3.500V4.200C7.600 4.900 5.500 7.400 5.500 10.500V15.500L3.500 18V19H20.500V18L18.500 15.500V10.500C18.500 7.400 16.400 4.900 13.500 4.200V3.500C13.500 2.700 12.800 2 12 2ZM9.800 20.500C10.100 21.500 11 22.200 12 22.200C13 22.200 13.900 21.500 14.200 20.500Z"/></svg>';

/* ---- 保存：l=[{h,m,d:[曜日 0〜6],on}]、d が空なら1回だけ ---- */
var st={s:'beep',l:[]},opt={},root=null,tag=null,box=null,timer=null;
function read(){
 try{var v=JSON.parse(localStorage.getItem('alarms')),o=[],i,j,e,d;if(!v)return;
  for(i=0;v.l&&i<v.l.length&&o.length<MAX;i++){e=v.l[i];d=[];
   if(!(e.h>=0&&e.h<24&&e.m>=0&&e.m<60))continue;
   for(j=0;j<7;j++)if(e.d&&e.d.indexOf(j)>=0)d.push(j);
   o.push({h:+e.h,m:+e.m,d:d,on:!!e.on});}
  st.l=o;for(i=0;i<SND.length;i++)if(SND[i][0]===v.s)st.s=v.s;
 }catch(e){}
}
function write(){try{localStorage.setItem('alarms',JSON.stringify(st));}catch(e){}}
function sort(){st.l.sort(function(a,b){return a.h*60+a.m-b.h*60-b.m;});}

/* ---- 時刻の計算 ---- */
function p2(n){return(n<10?'0':'')+n;}
function clock(h,m){return opt.h24&&!opt.h24()?(h%12||12)+':'+p2(m)+(h<12?' am':' pm'):h+':'+p2(m);}
/* t より後で最初に鳴る時刻 */
function nextOf(e,t){
 var i,n=new Date(t),d;
 for(i=0;i<8;i++){d=new Date(n.getFullYear(),n.getMonth(),n.getDate()+i,e.h,e.m,0,0);
  if(d.getTime()>t&&(!e.d.length||e.d.indexOf(d.getDay())>=0))return d.getTime();}
 return 0;
}
var snooze=0,last=new Date().getTime();
function next(){
 var i,t,now=new Date().getTime(),b=snooze;
 for(i=0;i<st.l.length;i++)if(st.l[i].on){t=nextOf(st.l[i],now);if(t&&(!b||t<b))b=t;}
 return b;
}
/* 毎秒呼ばれる。端末が少し眠っていても、10分以内なら遅れて鳴らす */
function check(now){
 var t=now.getTime(),i,e,w,hit=false;
 if(t<last||t-last>864e5)last=t-1000;
 for(i=0;i<st.l.length;i++){e=st.l[i];if(!e.on)continue;
  w=nextOf(e,Math.max(last,t-LATE));
  if(w&&w<=t){hit=true;if(!e.d.length)e.on=false;}}
 if(snooze&&t>=snooze){hit=hit||t-snooze<LATE;snooze=0;}
 last=t;
 if(hit){write();draw();start();}
 label();
}

/* ---- 音：ファイルを鳴らし、進まないときは作った音で補う ---- */
var a=null,ac=null,ready=false;
function prime(force){ /* 画面を押した操作のうちに呼ぶ */
 var i,use=force;for(i=0;i<st.l.length;i++)if(st.l[i].on)use=true;
 ready=true;
 if(!use)return;
 try{
  var A=window.AudioContext||window.webkitAudioContext;
  if(A){if(!ac)ac=new A();if(ac.state!=='running'&&ac.resume)ac.resume();
   var b=ac.createBufferSource();b.buffer=ac.createBuffer(1,1,22050);b.connect(ac.destination);b.start(0);}
 }catch(e){}
 if(a)return;
 try{
  var x=a=new Audio(BASE+'alarm/'+st.s+'.mp3?v=1'),q;x.preload='auto';
  /* 終わりまで来たら、音が大きくなった30秒の所へ戻って鳴らし続ける */
  x.onended=function(){if(x.want){play(x,30);}};
  q=x.play(); /* 出だしの無音のうちに止める */
  if(q&&q.then)q.then(function(){if(!x.want){x.pause();rew(x,0);}},function(){if(!x.want&&a===x)a=null;});else x.pause();
 }catch(e){a=null;}
}
function rew(x,t){try{x.currentTime=t;}catch(e){}}
function play(x,t){x.want=true;if(t>=0)rew(x,t);try{var q=x.play();if(q&&q['catch'])q['catch'](function(){});}catch(e){}}
function hush(){if(a){a.want=false;try{a.pause();}catch(e){}}}
function synth(){
 if(!ac||ac.state==='suspended'||ac.state==='interrupted'){if(ac&&ac.resume)try{ac.resume();}catch(e){}return false;}
 try{var i,o,g,t;for(i=0;i<3;i++){t=ac.currentTime+0.03+i*0.16;o=ac.createOscillator();g=ac.createGain();o.type='square';o.frequency.value=st.s==='gentle'?784:1976;
  g.gain.setValueAtTime(0.0001,t);g.gain.linearRampToValueAtTime(0.14,t+0.01);g.gain.setValueAtTime(0.14,t+0.08);g.gain.linearRampToValueAtTime(0.0001,t+0.1);
  o.connect(g);g.connect(ac.destination);o.start(t);o.stop(t+0.12);}return true;}catch(e){return false;}
}

/* ---- 鳴っている間 ---- */
var began=0,pos=-1,still=0;
function start(){
 if(box)return;
 snooze=0;began=new Date().getTime();pos=-1;still=0;clearTimeout(pv);
 box=document.createElement('div');box.id='alarm';
 box.innerHTML='<div class="m"></div><div class="bar"><button class="z">Snooze 5 min</button><button class="x">Stop</button></div>';
 document.body.appendChild(box);
 box.querySelector('.z').onclick=function(ev){ev.stopPropagation();end();snooze=new Date().getTime()+SNOOZE;label();};
 box.querySelector('.x').onclick=function(ev){ev.stopPropagation();end();};
 /* ボタン以外を押しても止めない。音が出ていなければ、ここで出す */
 box.onclick=function(){prime(true);if(a)play(a,-1);};
 if(opt.start)opt.start();
 if(a)play(a,0);
 timer=setInterval(beat,1000);setTimeout(beat,60);label();
}
function beat(){
 if(!box)return;
 if(new Date().getTime()-began>RING){end();return;}
 var c=a?a.currentTime:0,sound=true;
 if(a&&!a.paused&&c!==pos)still=0;else still++;
 pos=c;
 if(still>1){if(a&&a.paused)play(a,-1);sound=synth();}
 box.querySelector('.m').innerHTML=sound?'':'Tap for sound';
 if(opt.show)opt.show();
}
function end(){
 clearInterval(timer);hush();if(box)box.parentNode.removeChild(box);box=null;
 if(opt.end)opt.end();label();draw();
}

/* ---- 時計の下に出す、次のアラーム ---- */
function label(){
 if(!tag)return;
 var t=next(),d=new Date(t),s='';
 if(t&&!box){
  s=BELL+(t-new Date().getTime()>864e5?DAY[d.getDay()]+' ':'')+clock(d.getHours(),d.getMinutes())+(t===snooze?' snooze':'');
  if(!ready)s+=' &nbsp;–&nbsp; tap once to turn on the sound';
 }
 if(tag.last!==s){tag.last=s;tag.innerHTML=s;}
 if(opt.hint)opt.hint(!!s);
}

/* ---- 設定画面 ---- */
var nh=7,nm=0,pv=null;
function sel(n,f,v){var h='<select>',i;for(i=0;i<n;i++)h+='<option value="'+i+'"'+(i===v?' selected':'')+'>'+f(i)+'</option>';return h+'</select>';}
function left(t){var m=Math.max(1,Math.ceil((t-new Date().getTime())/60000)),d=Math.floor(m/1440),h=Math.floor(m%1440/60);m=m%60;
 return 'Next alarm in '+(d?d+' d ':'')+(h?h+' h ':'')+(d?'':m+' min');}
function bt(p,t,on,f){var b=document.createElement('button');b.innerHTML=t;b.className=on?'on':'';b.onclick=f;p.appendChild(b);return b;}
function draw(){
 if(!root)return;
 var i,t=next(),h24=!opt.h24||opt.h24(),top,l,o;
 root.innerHTML='<h2>Alarm</h2><div class="add">'+sel(24,function(i){return h24?''+i:(i%12||12)+(i<12?' am':' pm');},nh)+sel(60,p2,nm)+'</div><div class="l"></div><div class="msg"></div><div class="o"></div>';
 top=root.querySelector('.add');l=root.querySelector('.l');o=root.querySelector('.o');
 var s=top.getElementsByTagName('select');
 s[0].onchange=function(){nh=+this.value;};s[1].onchange=function(){nm=+this.value;};
 bt(top,'Add',false,function(){if(st.l.length>=MAX)return;nh=+s[0].value;nm=+s[1].value;st.l.push({h:nh,m:nm,d:[],on:true});sort();done();}).className='go';
 for(i=0;i<st.l.length;i++)row(l,st.l[i]);
 root.querySelector('.msg').innerHTML=(t?left(t)+'. ':'')+(st.l.length?'Keep this clock open, with the volume up and auto-lock off.':'');
 if(!st.l.length)return;
 for(i=0;i<SND.length;i++)(function(k){bt(o,k[1],st.s===k[0],function(){st.s=k[0];hush();a=null;write();draw();preview();});})(SND[i]);
 bt(o,'Test',false,function(){hush();prime(true);start();});
}
function row(l,e){
 var r=document.createElement('div'),d,i;r.className='row'+(e.on?'':' off');
 r.innerHTML='<b>'+clock(e.h,e.m)+'</b><small>'+(e.d.length===7?'Every day':e.d.length?'Weekly':'Once')+'</small><span></span><div></div>';
 d=r.querySelector('span');
 bt(d,e.on?'On':'Off',e.on,function(){e.on=!e.on;done();});
 bt(d,'Delete',false,function(){st.l.splice(st.l.indexOf(e),1);done();});
 d=r.querySelector('div');
 for(i=0;i<7;i++)(function(k){bt(d,DAY[k].slice(0,2),e.d.indexOf(k)>=0,function(){var j=e.d.indexOf(k);if(j<0)e.d.push(k);else e.d.splice(j,1);done();});})(ORDER[i]);
 l.appendChild(r);
}
function done(){write();prime();draw();label();}
/* 音を選んだときの試し聞き（3秒） */
function preview(){
 prime(true);if(!a)return;var x=a;play(x,24);clearTimeout(pv);
 pv=setTimeout(function(){if(!box&&x===a)hush();},3500);
}
function css(){
 var e=document.createElement('style');
 e.appendChild(document.createTextNode(
 '#alarm{position:absolute;top:0;left:0;width:100%;height:100%;z-index:60;cursor:pointer}'+
 '#alarm .m{position:absolute;left:0;bottom:27%;width:100%;text-align:center;font-size:20px;font-weight:600}'+
 '#alarm .bar{position:absolute;left:0;bottom:0;width:100%;height:26%;background:#000}'+
 '#alarm button{position:absolute;top:6%;height:78%;margin:0;padding:0;font-size:30px;font-weight:700}'+
 '#alarm .z{left:4%;width:44%;border-color:#555}#alarm .x{right:4%;width:44%;background:#fff;color:#000;border-color:#fff}'+
 '@media (max-width:500px){#alarm button{font-size:21px}}'+
 '#alnext{position:absolute;left:0;bottom:8px;bottom:calc(8px + env(safe-area-inset-bottom));width:100%;text-align:center;font-size:15px;line-height:18px;font-weight:600;color:#a0a0a0;pointer-events:none}'+
 '#alnext svg{width:16px;height:16px;margin-right:5px;vertical-align:-2px}'+
 '#alm .go{background:#fff;color:#000;border-color:#fff}'+
 '#alm .row{position:relative;max-width:560px;margin:0 0 10px;padding:9px 12px 4px;background:#161616}'+
 '#alm .row b{display:inline-block;font-size:30px;line-height:46px;font-weight:700;margin-right:10px}#alm .row small{font-size:13px;color:#bbb}'+
 '#alm .row.off b{color:#888}#alm .row span{position:absolute;right:12px;top:9px}#alm .row span button{margin:0 0 0 6px;padding:6px 12px}'+
 '#alm .row div{margin-top:6px;overflow:hidden}#alm .row div button{float:left;width:13.2%;margin:0 1% 6px 0;padding:0;font-size:15px;min-height:42px}'+
 '#alm .msg{font-size:14px;color:#bbb;margin:2px 0 10px;line-height:1.5}'));
 document.getElementsByTagName('head')[0].appendChild(e);
}
return {
 /* o：h24() 24時間表示か、start() 鳴り始め、show() 鳴っている間毎秒、end() 止めたとき、hint(有無) */
 init:function(el,o){opt=o;root=el;el.id='alm';css();read();tag=document.createElement('div');tag.id='alnext';
  document.body.insertBefore(tag,document.getElementById('panel'));last=new Date().getTime();draw();label();},
 check:check,prime:function(){prime();label();},draw:draw,ringing:function(){return !!box;}
};
})();
