/* 建設機械の時計（Construction Clock）に出てくる50種類の機械。
   絵は tools/petgen の道具で描いたコマ。img/名前.png：0〜3 走る 4〜11 作業　img/名前-b.png：作業の続き（12コマ）　-s：選ぶ画面用
   古い iPad の Safari でも動くよう、昔ながらの書き方にしている */
(function(){
var BASE=(function(){var s=document.getElementsByTagName('script'),u=s[s.length-1].src;return u.slice(0,u.lastIndexOf('/')+1);})();
var V='.png?v=1',X=-10,Y=-31,W=320,H=235.294,uid=0;
/* 名前:[作業の動き, 音, 数字の壊し方]。h：腕や荷台をゆっくり動かす s：ふるえる l：回り続ける */
var M={'shovel':['h','dig','smash'],'mini':['h','dig','smash'],'wheelex':['h','dig','smash'],'breaker':['s','break','smash'],'longreach':['h','crush','smash'],'crusher':['h','crush','smash'],'grapple':['h','dig','smash'],'magnet':['h','mag','smash'],'clam':['h','dig','smash'],'wreck':['h','ball','ball'],'miningshovel':['h','dig','smash'],'backhoe':['h','dig','smash'],'dozer':['h','dig','smash'],'scraper':['h','dig','smash'],'loader':['h','dig','smash'],'trackloader':['h','dig','smash'],'skid':['h','dig','smash'],'dump':['h','dump','topple'],'mining':['h','dump','topple'],'adt':['h','dump','topple'],'crawler':['h','dump','topple'],'forklift':['h','motor','lift'],'telehandler':['h','motor','lift'],'rough':['h','ball','ball'],'allterrain':['h','ball','ball'],'crawlercrane':['h','ball','ball'],'tower':['h','ball','ball'],'spider':['h','ball','ball'],'unic':['h','ball','ball'],'aerial':['h','motor','lift'],'scissor':['h','motor','lift'],'boomlift':['h','motor','lift'],'paver':['h','paver','topple'],'macadam':['s','roll','squash'],'tandem':['s','roll','squash'],'tire':['s','roll','squash'],'soil':['s','roll','squash'],'hand':['s','roll','squash'],'grader':['h','dig','smash'],'mill':['l','grind','smash'],'stabilizer':['l','grind','smash'],'water':['s','water','slide'],'sweeper':['l','sweep','slide'],'sign':['h','sign','slide'],'marker':['h','water','slide'],'mixer':['l','mix','topple'],'pump':['h','motor','lift'],'earthdrill':['l','grind','smash'],'pile':['s','pile','pile'],'shield':['l','grind','smash']};
/* 箱の中に機械を置く。pose(p,a)：p 走った距離（コマ送り）、a 作業の進み 0〜1（走るときは null） */
function make(box,id){
 var u='mac'+(++uid),m=M[id],at=-1,two=m[0]==='h';
 function im(n){return '<image class="'+n+'" x="'+X+'" y="'+Y+'" width="'+W*4+'" height="'+H*3+'" preserveAspectRatio="none" xlink:href="'+BASE+'img/'+id+(n==='ib'?'-b':'')+V+'"/>';}
 box.innerHTML='<svg viewBox="0 -12 300 200" xmlns:xlink="http://www.w3.org/1999/xlink"><defs><clipPath id="'+u+'"><rect x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'"/></clipPath></defs><g clip-path="url(#'+u+')">'+im('ia')+(two?im('ib'):'')+'</g></svg>';
 var A=box.querySelector('.ia'),B=box.querySelector('.ib');
 function put(e,f){e.setAttribute('x',f<0?-9999:X-W*(f%4));e.setAttribute('y',Y-H*Math.floor(Math.max(0,f)/4));}
 function pose(p,a){
  var f;
  if(a===null||a<=0)f=((Math.floor(p)%4)+4)%4;
  else if(two)f=3+Math.max(1,Math.min(20,Math.round(a*20)));
  else f=4+Math.max(0,Math.min(7,Math.floor(a*8)));
  if(f===at)return;at=f;put(A,f<12?f:-1);if(B)put(B,f<12?-1:f-12);
 }
 pose(0,null);
 return {pose:pose,kind:m[0],mode:m[2],rise:id==='tower'};
}
function thumb(box,id){
 box.innerHTML='<svg viewBox="0 -12 300 200" xmlns:xlink="http://www.w3.org/1999/xlink"><image x="'+X+'" y="'+Y+'" width="'+W+'" height="'+H+'" preserveAspectRatio="none" xlink:href="'+BASE+'img/'+id+'-s'+V+'"/></svg>';
}
/* 「ランダム」の印（さいころ） */
function dice(box){
 function die(x,y,r,f,dots){var o='<g transform="translate('+x+' '+y+') rotate('+r+')"><rect x="-44" y="-44" width="88" height="88" rx="17" fill="'+f+'"/>',i;
  for(i=0;i<dots.length;i+=2)o+='<circle cx="'+dots[i]*23+'" cy="'+dots[i+1]*23+'" r="9.500" fill="#fff"/>';return o+'</g>';}
 box.innerHTML='<svg viewBox="0 -12 300 200">'+die(104,86,-14,'#3f7bff',[-1,-1,1,1,0,0])+die(202,104,13,'#ff4a4a',[-1,-1,1,-1,-1,1,1,1,0,0])+'</svg>';
}
/* ランダム：50種類をよく混ぜて順に出す。ひと回りするまで同じ機械は出ない */
var bag=[];
function pick(prev){
 var i,j,t,l=window.MACS.list;
 if(!bag.length){for(i=0;i<l.length;i++)bag.push(l[i][0]);for(i=bag.length-1;i>0;i--){j=Math.floor(Math.random()*(i+1));t=bag[i];bag[i]=bag[j];bag[j]=t;}if(bag[bag.length-1]===prev)bag.unshift(bag.pop());}
 return bag.pop();
}
window.MACS={make:make,thumb:thumb,dice:dice,pick:pick,has:function(id){return id in M;},sound:function(id){return BASE+'snd/'+M[id][1]+'.mp3?v=1';},list:[
 ['shovel','Excavator','油圧ショベル'],
 ['mini','Mini excavator','ミニショベル'],
 ['wheelex','Wheeled excavator','ホイールショベル'],
 ['breaker','Hydraulic breaker','油圧ブレーカー'],
 ['longreach','Demolition machine','ロングリーチ解体機'],
 ['crusher','Concrete crusher','圧砕機'],
 ['grapple','Grapple','フォークグラップル'],
 ['magnet','Magnet handler','マグネット機'],
 ['clam','Clamshell','クラムシェル'],
 ['wreck','Wrecking ball','鉄球クレーン'],
 ['miningshovel','Mining shovel','ローディングショベル'],
 ['backhoe','Backhoe loader','バックホーローダー'],
 ['dozer','Bulldozer','ブルドーザー'],
 ['scraper','Motor scraper','モータースクレーパー'],
 ['loader','Wheel loader','ホイールローダー'],
 ['trackloader','Track loader','トラックローダー'],
 ['skid','Skid steer','スキッドステア'],
 ['dump','Dump truck','ダンプトラック'],
 ['mining','Mining dump truck','重ダンプ'],
 ['adt','Articulated hauler','中折れダンプ'],
 ['crawler','Crawler carrier','クローラーダンプ'],
 ['forklift','Forklift','フォークリフト'],
 ['telehandler','Telehandler','テレハンドラー'],
 ['rough','Rough terrain crane','ラフター'],
 ['allterrain','All terrain crane','オールテレーン'],
 ['crawlercrane','Crawler crane','クローラークレーン'],
 ['tower','Tower crane','タワークレーン'],
 ['spider','Spider crane','カニクレーン'],
 ['unic','Loader crane truck','ユニック車'],
 ['aerial','Bucket truck','高所作業車'],
 ['scissor','Scissor lift','シザースリフト'],
 ['boomlift','Boom lift','ブームリフト'],
 ['paver','Asphalt paver','アスファルト舗装機'],
 ['macadam','Three wheel roller','マカダムローラー'],
 ['tandem','Tandem roller','タンデムローラー'],
 ['tire','Pneumatic roller','タイヤローラー'],
 ['soil','Vibratory roller','振動ローラー'],
 ['hand','Walk-behind roller','ハンドガイドローラー'],
 ['grader','Motor grader','モーターグレーダー'],
 ['mill','Cold planer','路面切削機'],
 ['stabilizer','Road stabilizer','ロードスタビライザー'],
 ['water','Water truck','散水車'],
 ['sweeper','Street sweeper','路面清掃車'],
 ['sign','Arrow board truck','標識車'],
 ['marker','Line marking truck','ラインマーカー車'],
 ['mixer','Concrete mixer','ミキサー車'],
 ['pump','Concrete pump','コンクリートポンプ車'],
 ['earthdrill','Drilling rig','アースドリル'],
 ['pile','Pile driver','杭打機'],
 ['shield','Tunnel boring machine','シールドマシン']]};
})();
