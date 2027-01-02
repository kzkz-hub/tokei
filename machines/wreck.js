/* 時計の数字を壊して、上から吊って元に戻す。
   壊し方：ball 上から吊った鉄球で砕く／smash 機械が砕く／pile 杭打ちの振動で砕ける／topple 倒れて砕ける／
   squash ローラーでぺしゃんこ／slide 横へどく／lift クレーンのフックで持ち上げる
   古い iPad の Safari でも動くよう、昔ながらの書き方にしている */
(function(){
/* 鉄球の横の位置。0 は画面の左はし、1 は右はし（はみ出す分は off）。sec は時報からの秒数 */
var KEY=[[4.7,-1],[6.5,0.56],[7.7,0.02],[9.4,2]];
function ballX(t,off){
 function at(v){return v===-1?-off:v===2?1+off:v;}
 if(t<=KEY[0][0])return at(-1);
 for(var i=1;i<KEY.length;i++)if(t<KEY[i][0]){var a=KEY[i-1],b=KEY[i],p=(t-a[0])/(b[0]-a[0]);p=(1-Math.cos(Math.PI*p))/2;return at(a[1])+(at(b[1])-at(a[1]))*p;}
 return at(2);
}
function clamp(x){return Math.max(0,Math.min(1,x));}
function ease(x){x=clamp(x);return x*x*(3-2*x);}
function out(x){x=clamp(x);return 1-Math.pow(1-x,3);}
function el(w,h){var c=document.createElement('canvas');c.width=Math.max(1,Math.ceil(w));c.height=Math.max(1,Math.ceil(h));return c;}
/* o：{mode,W,H,base,vis,geo,font,under,over}  under：機械の後ろの画用紙  over：手前の画用紙 */
function start(o){
 var R=Math.min(2,window.devicePixelRatio||1),W=o.W,H=o.H,vis=o.vis,base=o.base,a=o.under.getContext('2d'),b=o.over.getContext('2d'),G=[],P=[],D=[],last=null,i,mode=o.mode,shake=0;
 function size(c){c.width=Math.round(W*R);c.height=Math.round(H*R);c.style.width=W+'px';c.style.height=H+'px';c.style.display='block';}
 size(o.under);size(o.over);
 /* 数字1つを絵にする */
 function glyph(q,sz){
  var w=vis*1.25,h=vis*1.3,c=el(w*R,h*R),x=c.getContext('2d');x.scale(R,R);x.font=o.font.w+' '+sz+'px '+o.font.f;x.textAlign='center';x.textBaseline='alphabetic';x.fillStyle=q.col;x.fillText(q.c,w/2,vis*1.14);
  return {c:c,w:w,h:h,x:q.x,by:vis*1.14,hit:null,n:0};
 }
 function make(){var l=[],g=o.geo(),i;for(i=0;i<g.items.length;i++)l.push(glyph(g.items[i],g.size));return l;}
 G=make();
 /* 壊れる時刻 */
 var n=G.length,rb=vis*0.40,off=(rb+30)/W,order=n===4?[2,1,3,0]:n===3?[1,2,0]:[0,1,2,3];
 var T={smash:[5.6,6.5,7.4,8.3],pile:[5.5,6.7,7.9,9.0],topple:[6.3,6.55,6.8,7.05],slide:[7.4,7.25,7.1,6.95],lift:[6.0,6.12,6.24,6.36]}[mode];
 for(i=0;i<n;i++){
  var g=G[i];
  if(mode==='ball'){
   /* 1回目の振りで左半分、2回目で右半分 */
   var t,from=i<n/2?4.7:7.7;for(t=from;t<9.4;t+=0.01)if(ballX(t,off)*W+rb*0.75>=g.x-vis*0.12)break;g.t=t;
  }else if(mode==='squash')g.t=null;
  else if(mode==='smash'||mode==='pile')g.t=T[order.indexOf(i)];
  else g.t=T[i]===undefined?T[3]:T[i];
 }
 /* 数字を破片に切り分ける。rot：倒れたときの角度 */
 function shatter(g,hx,hy,pow,rot,px,py){
  var nx=4,ny=6,V=[],i,j,w0=vis*0.98,x0=(g.w-w0)/2,h0=vis*1.06,y0=g.by-vis*1.03,cw=w0/nx,ch=h0/ny;
  for(j=0;j<=ny;j++)for(i=0;i<=nx;i++)V.push([x0+cw*(i+(i>0&&i<nx?(Math.random()-0.5)*0.62:0)),y0+ch*(j+(j>0&&j<ny?(Math.random()-0.5)*0.62:0))]);
  for(j=0;j<ny;j++)for(i=0;i<nx;i++){
   var k=j*(nx+1)+i,q=[V[k],V[k+1],V[k+nx+2],V[k+nx+1]],X=Math.min(q[0][0],q[3][0]),Y=Math.min(q[0][1],q[1][1]),X2=Math.max(q[1][0],q[2][0]),Y2=Math.max(q[2][1],q[3][1]),w=X2-X,h=Y2-Y,c=el(w*R,h*R),x=c.getContext('2d'),m;
   x.scale(R,R);x.beginPath();for(m=0;m<4;m++)x[m?'lineTo':'moveTo'](q[m][0]-X,q[m][1]-Y);x.closePath();x.save();x.clip();x.drawImage(g.c,-X,-Y,g.w,g.h);x.restore();
   var full=x.getImageData(0,0,c.width,c.height).data,s=0,z;for(z=3;z<full.length;z+=64)if(full[z]>60)s++;
   if(s<full.length/64*0.06)continue;
   /* 割れ口を少し暗くして、かけらに見せる */
   x.globalCompositeOperation='source-atop';x.strokeStyle='rgba(0,0,0,.42)';x.lineWidth=vis*0.018;x.stroke();
   var cx=g.x-g.w/2+X+w/2,cy=base-g.by+Y+h/2,co=Math.cos(rot||0),si=Math.sin(rot||0);
   if(rot){var dx=cx-px,dy=cy-py;cx=px+dx*co-dy*si;cy=py+dx*si+dy*co;}
   var ex=cx-hx,ey=cy-hy,d=Math.sqrt(ex*ex+ey*ey)+vis*0.12,f=pow*vis*(0.55+0.75*Math.random())*Math.min(2.2,vis*0.45/d+0.35);
   P.push({c:c,w:w,h:h,x:cx,y:cy,r:rot||0,vx:ex/d*f*1.5+(Math.random()-0.5)*vis*0.7,vy:ey/d*f*1.2-vis*(0.5+Math.random()*1.5)*pow,vr:(Math.random()-0.5)*11,g:base-Math.min(w,h)*0.32-Math.random()*vis*0.05,on:false});
  }
  for(i=0;i<9;i++)D.push({x:hx+(Math.random()-0.5)*vis*0.7,y:hy+(Math.random()-0.5)*vis*0.5,r:vis*(0.06+Math.random()*0.10),t:0,vx:(Math.random()-0.5)*vis*0.9,vy:-Math.random()*vis*0.4});
  shake=1;
 }
 function dust(x,k){for(var i=0;i<k;i++)D.push({x:x+(Math.random()-0.5)*vis*0.8,y:base-Math.random()*vis*0.05,r:vis*(0.04+Math.random()*0.06),t:0,vx:(Math.random()-0.5)*vis*1.1,vy:-Math.random()*vis*0.2});}
 function draw(x,g,dx,dy,rot,sx,sy,px,py){
  x.save();x.translate((px===undefined?g.x:px)+dx,(py===undefined?base:py)+dy);if(rot)x.rotate(rot);x.scale(sx||1,sy||1);
  x.drawImage(g.c,(px===undefined?0:g.x-px)-g.w/2,(py===undefined?0:base-py)-g.by,g.w,g.h);x.restore();
 }
 /* 重機のフックとワイヤー。先は数字の上 */
 function hook(x,cx,ty,w){
  var s=vis*0.085,y=ty-vis*0.34;x.lineWidth=Math.max(2,vis*0.012);x.strokeStyle='#b4bac2';
  x.beginPath();x.moveTo(cx-s*0.25,-20);x.lineTo(cx-s*0.25,y);x.moveTo(cx+s*0.25,-20);x.lineTo(cx+s*0.25,y);x.stroke();
  x.fillStyle='#f2b01a';x.fillRect(cx-s*0.75,y-s*0.3,s*1.5,s*1.5);x.fillStyle='#232428';x.fillRect(cx-s*0.75,y+s*0.25,s*1.5,s*0.35);
  x.lineWidth=Math.max(3,vis*0.022);x.strokeStyle='#d5dae0';x.beginPath();x.arc(cx,y+s*1.95,s*0.55,-Math.PI*0.5,Math.PI*0.85,false);x.stroke();
  if(w){x.lineWidth=Math.max(2,vis*0.010);x.strokeStyle='#b4bac2';x.beginPath();x.moveTo(cx,y+s*2.4);x.lineTo(cx-w,ty+vis*0.03);x.moveTo(cx,y+s*2.4);x.lineTo(cx+w,ty+vis*0.03);x.stroke();}
 }
 function ball(x,t){
  var px=W/2,py=-H*0.9,y0=base-vis*0.5,L=y0-py,bx=ballX(t,off)*W,by=py+Math.sqrt(Math.max(1,L*L-(bx-px)*(bx-px))),dx=bx-px,dy=by-py,d=Math.sqrt(dx*dx+dy*dy),ux=dx/d,uy=dy/d,i;
  x.lineCap='round';x.strokeStyle='#8f959e';x.lineWidth=Math.max(4,vis*0.03);x.beginPath();x.moveTo(px,py);x.lineTo(bx-ux*rb,by-uy*rb);x.stroke();
  x.strokeStyle='#3c4047';x.lineWidth=Math.max(2,vis*0.014);x.setLineDash&&x.setLineDash([vis*0.03,vis*0.04]);x.beginPath();x.moveTo(px,py);x.lineTo(bx-ux*rb,by-uy*rb);x.stroke();x.setLineDash&&x.setLineDash([]);
  x.strokeStyle='#aab0b8';x.lineWidth=vis*0.035;x.beginPath();x.arc(bx-ux*(rb+vis*0.05),by-uy*(rb+vis*0.05),vis*0.055,0,Math.PI*2,false);x.stroke();
  var g=x.createRadialGradient(bx-rb*0.38,by-rb*0.42,rb*0.05,bx,by,rb);g.addColorStop(0,'#eef1f4');g.addColorStop(0.18,'#a9b0ba');g.addColorStop(0.55,'#5d636d');g.addColorStop(0.88,'#2c3037');g.addColorStop(1,'#484d56');
  x.fillStyle=g;x.beginPath();x.arc(bx,by,rb,0,Math.PI*2,false);x.fill();x.strokeStyle='rgba(0,0,0,.75)';x.lineWidth=Math.max(2,vis*0.012);x.stroke();
  /* すり傷 */
  x.strokeStyle='rgba(255,255,255,.18)';x.lineWidth=Math.max(1,vis*0.006);for(i=0;i<5;i++){x.beginPath();x.arc(bx+rb*(0.1*i-0.1),by+rb*(0.12*i-0.05),rb*(0.55-0.05*i),0.3+i*0.5,0.8+i*0.5,false);x.stroke();}
  return {x:bx,y:by};
 }
 var BACK=mode==='squash'?11.2:9.9,NG=null,K=[],END=13.1;
 return {end:END,
  /* t：時報からの秒数  front：機械の前の端の位置 */
  step:function(t,front){
   var dt=last===null?0.016:Math.min(0.04,Math.max(0,t-last)),i,g,p,q,fade=1;last=t;
   a.setTransform(R,0,0,R,0,0);b.setTransform(R,0,0,R,0,0);a.clearRect(0,0,W,H);b.clearRect(0,0,W,H);
   shake*=Math.pow(0.02,dt);if(shake>0.03)a.translate((Math.random()-0.5)*shake*vis*0.05,(Math.random()-0.5)*shake*vis*0.05);
   a.globalCompositeOperation='screen';
   for(i=0;i<G.length;i++){
    g=G[i];if(g.gone&&mode!=='squash')continue;
    if(mode==='squash'){
     if(g.t===null&&front>g.x){g.t=t;shake=0.6;dust(g.x,5);}
     var k=g.t===null?1:1-0.91*out((t-g.t)/0.28);
     if(t>BACK+i*0.16){p=(t-BACK-i*0.16)/0.95;k=p>=1?1:0.09+0.91*(1-Math.exp(-5.5*p)*Math.cos(p*13));if(!g.up){g.up=1;dust(g.x,4);}}
     draw(a,g,0,0,0,1+(1-k)*0.22,k);continue;
    }
    if(t<g.t){
     /* 壊れる直前はふるえる */
     var near=(mode==='smash'||mode==='pile')&&t>g.t-0.7?vis*0.012:mode==='pile'&&t>5.5?vis*0.005:0;draw(a,g,(Math.random()-0.5)*near,(Math.random()-0.5)*near,0);continue;
    }
    p=t-g.t;
    if(mode==='topple'){
     var rot=Math.min(1.45,2.9*p*p+0.25*p),hx=g.x+vis*0.26;if(rot>=1.45){g.gone=true;shatter(g,hx+vis*0.4,base+vis*0.05,0.75,rot,hx,base);dust(hx+vis*0.4,8);}else draw(a,g,0,0,rot,1,1,hx,base);
    }else if(mode==='slide'){
     draw(a,g,out(p/1.0)*0+W*1.2*Math.pow(clamp(p/1.5),2.2),0,0);if(p>1.5)g.gone=true;
    }else if(mode==='lift'){
     q=Math.pow(clamp(p/1.7),2);draw(a,g,0,-q*(base+vis*0.6),Math.sin(t*3+i)*0.03*q);if(p>1.7)g.gone=true;
    }else{
     g.gone=true;if(mode==='ball')shatter(g,g.x-vis*0.5*(1),base-vis*0.5,1.25);else shatter(g,g.x+(Math.random()-0.5)*vis*0.3,base-vis*(mode==='pile'?0.15:0.4),mode==='pile'?0.8:0.95);
    }
   }
   if(mode==='lift')for(i=0;i<G.length;i++){
    g=G[i];p=t-g.t;var ty=base-vis*1.0,y=p<0?ty-(1-ease((t-4.7-i*0.06)/1.15))*(base+vis*0.2):ty-Math.pow(clamp(p/1.7),2)*(base+vis*0.6);if(p<1.8&&t>4.7)hook(b,g.x,y,vis*0.2);
   }
   /* 破片 */
   if(t>BACK-0.35)fade=1-clamp((t-BACK+0.35)/0.7);
   if(fade>0){
    a.globalAlpha=fade;a.globalCompositeOperation='source-over';
    for(i=0;i<P.length;i++){
     q=P[i];
     if(!q.on){
      q.vy+=vis*5.2*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.r+=q.vr*dt;
      if(q.y>q.g){q.y=q.g;if(Math.abs(q.vy)<vis*0.55){q.on=true;}q.vy*=-0.30;q.vx*=0.55;q.vr*=0.45;}
     }
     a.save();a.translate(q.x,q.y);a.rotate(q.r);a.drawImage(q.c,-q.w/2,-q.h/2,q.w,q.h);a.restore();
    }
    a.globalAlpha=1;a.globalCompositeOperation='screen';
   }else P=[];
   /* 新しい数字が吊られて降りてくる */
   if(mode!=='squash'&&t>BACK){
    if(!NG){NG=make();for(i=0;i<NG.length;i++)K.push(false);}
    for(i=0;i<NG.length;i++){
     g=NG[i];p=(t-BACK-i*0.18)/1.5;if(p<=0)continue;
     var e=1-Math.pow(1-clamp(p),2.4),yy=-(1-e)*(base+vis*0.5),sw=Math.sin(t*4.2+i*1.3)*0.05*(1-e);
     if(p>=1&&!K[i]){K[i]=true;dust(g.x,6);shake=Math.max(shake,0.35);}
     draw(a,g,0,yy,sw);
     var up=p>1.12?Math.pow((p-1.12)*1.9,2)*(base+vis*0.3):0;if(up<base+vis*0.3)hook(b,g.x,base-vis*1.0+yy-up,up?0:vis*0.2);
    }
   }
   a.globalCompositeOperation='source-over';
   /* 土ぼこり */
   for(i=D.length-1;i>=0;i--){q=D[i];q.t+=dt;if(q.t>0.9){D.splice(i,1);continue;}q.x+=q.vx*dt;q.y+=q.vy*dt;q.vx*=0.96;b.globalAlpha=0.34*(1-q.t/0.9);b.fillStyle='#b9b2a6';b.beginPath();b.arc(q.x,q.y,q.r*(1+q.t*2.2),0,Math.PI*2,false);b.fill();}
   b.globalAlpha=1;
   if(mode==='ball'&&t>4.6&&t<9.5)ball(b,t);
  },
  stop:function(){o.under.style.display=o.over.style.display='none';o.under.width=o.over.width=1;}
 };
}
window.WRECK={start:start,ballX:ballX};
})();
