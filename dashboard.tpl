<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>四旋翼姿态实验台 · 离线仿真</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f8;color:#163349;font:15px/1.62 "Microsoft YaHei","PingFang SC",system-ui,sans-serif;font-variant-numeric:tabular-nums}
main{width:min(1180px,95%);margin:24px auto 34px}h1,h2,p,figure{margin:0}h1{font-size:clamp(24px,3vw,31px);line-height:1.4;letter-spacing:.02em;font-weight:700}
header,.head,.play,.foot,.stats,.legend,nav,.hint{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header,.head,.foot,.stats{justify-content:space-between}
header{margin-bottom:17px}header p,.foot,small,.minor{font-size:13px;color:#546e80}header p{margin-top:5px}.eyebrow{color:#007871;font:bold 12px/1.6 Consolas,monospace;letter-spacing:.13em}
.stamp{border:1px solid #c4d7df;padding:7px 15px;border-radius:5px;color:#3f6173;background:white;font-size:13px}
button,select{color:inherit;font:inherit;cursor:pointer;border:1px solid #c7d7df;border-radius:7px;padding:7px 14px;background:white}button:hover,select:hover{background:#edf7f8}button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #f7b855;outline-offset:3px}
nav{gap:8px}nav button{font-weight:600}nav button span{font:13px Consolas,monospace;margin-right:7px;opacity:.78}
button[aria-pressed=true],#play{background:#12354a;color:white;border-color:#12354a}#play{min-width:74px}#play:hover{background:#1b4a61}.hint{margin:14px 0;padding:11px 16px;background:#e0f0ef;border-radius:7px;color:#16575a;gap:6px 18px}
.hint b{color:#0c665e}.hint button{padding:0;border:0;background:none;color:#006868;font-size:14px;text-decoration:underline;text-underline-offset:4px}
section{display:grid;grid-template-columns:minmax(0,1.8fr) minmax(295px,1fr);gap:15px}
article{background:white;border:1px solid #d9e3e9;border-radius:12px;padding:18px 20px;min-width:0}
h2{font-size:17px}.head{gap:5px 8px}.legend{font-size:13px;gap:12px;color:#415c71}.legend span:before{content:"";display:inline-block;width:19px;vertical-align:middle;margin-right:5px;border-top:3px solid var(--c)}.legend .dash:before{border-top-style:dashed}
.plot{margin:7px 0 4px}canvas{display:block;width:100%;height:192px;cursor:crosshair;touch-action:pan-y}#rates{height:124px}.play{margin-top:6px;border-top:1px solid #e7eef1;padding-top:13px;gap:8px}.play button,.play select{font-size:14px;padding:7px 12px}
input{flex:1;min-width:78px;accent-color:#037f79}.time{font:600 16px Consolas,monospace;min-width:72px;color:#007970;text-align:right}
#status{font-size:13px;padding:3px 8px;background:#e4f4ef;color:#066a60;border-radius:4px}#status.alert{background:#fff0df;color:#9a4b0b}aside{margin:12px 0 2px;border-top:1px solid #e7eef1;padding-top:11px}
svg{display:block;width:100%;max-width:315px;margin:6px auto}.ring{fill:white;stroke:#e6edf0;stroke-width:7}.arc{fill:none;stroke:#09857f;stroke-linecap:round;transform:rotate(-90deg);transform-box:fill-box;transform-origin:center}.percent{font:600 17px Consolas,monospace;fill:#15364d}.label{font:14px "Microsoft YaHei",sans-serif;fill:#45647c}
.readings,.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px 14px}.readings div{padding:5px 0}
.readings span,.stats span{display:block;color:#587082;font-size:13px}.readings b,.stats b{font:600 clamp(15px,1.75vw,21px)/1.5 Consolas,monospace;white-space:nowrap}
.stats{background:#14344a;color:white;border-radius:10px;padding:15px 22px;margin-top:15px;grid-template-columns:1.2fr repeat(3,1fr);gap:14px}
.stats span{color:#c7dbe4}.stats b{color:#a4e8d5;font-size:22px}.stats div:not(:first-child){border-left:1px solid #466173;padding-left:20px}
.foot{gap:4px 12px;margin-top:13px}a{color:#006967;text-decoration:underline;text-underline-offset:3px}.link{display:flex;gap:14px}.muted{color:#476174}.hide{display:none!important}
@media(max-width:900px){section{grid-template-columns:1fr}.instrument{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:center}.instrument .head{grid-column:span 2}.readings{grid-template-columns:repeat(2,minmax(0,1fr))}.stats{grid-template-columns:repeat(2,1fr)}.stats div:nth-child(3){border-left:0;padding:0}}
@media(max-width:550px){main{width:94%;margin-top:17px}header{gap:7px}.stamp{padding:3px 9px}article{padding:14px 11px}.hint{padding:10px 12px}nav{display:grid;grid-template-columns:repeat(2,1fr);gap:6px}nav button{font-size:14px;padding:6px}input{flex-basis:100%;order:-1}.instrument{display:block}.readings{grid-template-columns:repeat(3,1fr);gap:4px}.legend{gap:5px 8px}.legend span:before{width:12px}.stats{padding:12px;gap:8px}.stats b{font-size:18px}.stats div:not(:first-child){padding-left:9px}.stats div:nth-child(3){padding-left:0}.time{margin-left:auto}.minor{font-size:12px}}
</style></head><body><main>
<header><div><div class="eyebrow">FLIGHT LAB &nbsp; / &nbsp; 02</div><h1>四旋翼姿态实验台</h1><p>仿真回放　 /　合成惯性测量 · 姿态估计 · 串级控制 · 四路混控。全程离线，无硬件输出。</p></div><div class="stamp" id="params"></div></header>
<nav id="nav" aria-label="切换实验"></nav>
<div class="hint"><b>观察要点</b><span id="tip"></span><button id="jump"></button></div>
<section>
<article>
<div class="head"><h2>横滚角 <small>°</small></h2><div class="legend"><span class="dash" style="--c:#4e5b7b">目标</span><span style="--c:#00837c">机体真值</span><span class="dash" style="--c:#d05731">估计值</span><span id="ref" style="--c:#b1bdc8">基准真值</span></div></div>
<figure class="plot"><canvas id="angles" aria-label="横滚角随时间变化，点击选择时刻"></canvas></figure>
<div class="head"><h2>横滚角速度 <small>°/s</small></h2><div class="legend"><span class="dash" style="--c:#4e5b7b">外环指令</span><span style="--c:#00837c">陀螺读数</span></div></div>
<figure class="plot"><canvas id="rates" aria-label="横滚角速度随时间变化，点击选择时刻"></canvas></figure>
<div class="play"><button id="play">播放</button><button id="reset">回到起点</button><input type="range" id="slider" value="0" min="0" step="1" aria-label="选择仿真时刻"><select id="speed" aria-label="回放速度"><option value=".25">0.25×</option><option value=".5">0.5×</option><option selected value="1">1×</option></select><output id="time" class="time"></output></div>
</article>
<article class="instrument">
<div class="head"><h2>虚拟推力指令 <small>俯视</small></h2><span id="status"></span></div>
<svg viewBox="0 0 318 248" role="img" aria-label="四路指令百分比，左前、右前、左后、右后，机头向上">
<path d="M68 65L250 183M250 65L68 183" fill="none" stroke="#b7cad4" stroke-width="8"/><path d="M159 88L184 147L159 137L134 147Z" fill="#183d55"/>
<text x="159" y="72" text-anchor="middle" class="label">机头</text>
<g id="motors" text-anchor="middle"></g>
</svg>
<div><div class="minor">圆环显示归一化指令，机体模型另计 35 ms 推力响应时间常数。这里只模拟转动。</div>
<aside class="readings" id="values"></aside>
</div></article>
</section>
<div class="stats"><div><h2>本组统计</h2><span id="length"></span></div><div><span>横滚跟踪误差 RMS</span><b id="track"></b></div><div><span>横滚估计误差 RMS</span><b id="estimate"></b></div><div><span>混控限幅时长</span><b id="limited"></b></div></div>
<div class="foot"><span>点击曲线或拖动滑块逐帧查看。RMS 表示均方根，计算细节见手册。</span><span class="link"><a href="gnss.html">定位与相机</a><a href="docs/experiments.md">实验手册</a><a href="flight_lab.py">Python 源码</a></span></div>
<noscript>请启用本地 JavaScript 以查看回放，或直接阅读同目录实验手册。</noscript>
</main><script>
"use strict";
const lab=__EXPERIMENT_DATA__;
const $=id=>document.getElementById(id),t=x=>x*lab.dt,fmt=x=>x.toFixed(3)+" s";
const motors=[["fl","左前",68,65],["fr","右前",250,65],["rl","左后",68,183],["rr","右后",250,183]];
const readouts=[["target","目标角","°"],["roll","真值","°"],["estimate","估计角","°"],["rate_ref","指令 °/s",""],["gyro","测量 °/s",""],["scale","差动比例","%"]];
let key,run,s,frame=0,playing=false,start=0,raf=0;
$("params").textContent=Math.round(1/lab.dt)+" Hz   ·   P = "+lab.gain+"（基准）   ·   种子 "+lab.seed;
Object.keys(lab.cases).forEach((id,i)=>{
 let button=document.createElement("button"); button.innerHTML="<span>0"+(i+1)+"</span>"+lab.cases[id].title; button.id="tab"+id;button.onclick=()=>select(id);$("nav").appendChild(button);
});
$("motors").innerHTML=motors.map(([id,title,x,y])=>
 '<g transform="translate('+x+' '+y+')"><circle class="ring" r="40"/><circle r="40" class="ring arc" pathLength="100" id="'+id+'"/><text class="percent" y="6" id="m'+id+'"></text><text class="label" y="'+(y<100?-50:61)+'">'+title+'</text></g>').join("");
$("values").innerHTML=readouts.map(([id,title])=>'<div><span>'+title+'</span><b id="val'+id+'"></b></div>').join("");
const pad=37,right=12;
function graph(id,curves,step){
 const el=$(id), w=el.clientWidth,h=el.clientHeight,dpr=Math.min(3,window.devicePixelRatio||1);
 if(el.width!==Math.round(w*dpr)||el.height!==Math.round(h*dpr)){el.width=Math.round(w*dpr);el.height=Math.round(h*dpr)}
 const ctx=el.getContext("2d");ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
 const end=h-24,x=sec=>pad+(w-pad-right)*sec/lab.duration;
 let upper=0,lower=0;
 for(const [v] of curves){upper=Math.max(upper,...v);lower=Math.min(lower,...v)}
 const hi=Math.ceil((upper+step*.10)/step)*step,lo=Math.floor((lower-step*.10)/step)*step;
 const y=v=>end-(end-11)*(v-lo)/(hi-lo);
 function segment(x0,y0,x1,y1,c){ctx.beginPath();ctx.lineWidth=1;ctx.strokeStyle=c;ctx.moveTo(x0,y0);ctx.lineTo(x1,y1);ctx.stroke()}
 ctx.font="12px Consolas,monospace";ctx.textAlign="right";ctx.fillStyle="#5d7182";ctx.setLineDash([]);
 for(let v=lo;v<=hi;v+=step){segment(pad,y(v),w-right,y(v),v===0?"#bbcdd6":"#e3eaed");ctx.fillText(String(v),pad-7,y(v)+4)}
 ctx.textAlign="center";
 for(let sec=0;sec<=lab.duration;sec+=2){segment(x(sec),11,x(sec),end,"#e5edf0");ctx.fillText(sec+"s",x(sec),h-6)}
 if(key==="gust"){ctx.fillStyle="#e9963540";ctx.fillRect(x(3),11,x(3.35)-x(3),end-11)}
 if(run.stop){let stop=x(t(s.roll.length));ctx.fillStyle="#fff2e4";ctx.fillRect(stop,11,w-right-stop,end-11);ctx.fillStyle="#98491d";ctx.fillText("测量中止",stop+(w-right-stop)/2,end/2)}
 for (const [values,c,dash,width] of curves){
  ctx.strokeStyle=c;ctx.setLineDash(dash);ctx.lineWidth=width;ctx.beginPath();values.forEach((v,i)=>ctx.lineTo(x(t(i)),y(v)));ctx.stroke();
 }
 const cx=x(t(frame));ctx.setLineDash([]);segment(cx,10,cx,end,"#14344a");
 for(const [values,c] of curves){
  if(frame>=values.length)continue;
  ctx.beginPath();ctx.arc(cx,y(values[frame]),3.5,0,Math.PI*2);ctx.fillStyle=c;ctx.fill();ctx.lineWidth=1;ctx.strokeStyle="#fff";ctx.stroke();
 }
}
function render(i){
 frame=Math.max(0,Math.min(Number($("slider").max),Math.round(i)));
 $("slider").value=frame;$("time").textContent=fmt(t(frame));
 let missing=frame>=s.roll.length,limited=!missing && s.scale[frame]<1;
 $("status").textContent=missing?run.stop:(limited?"差动限幅中":"未限幅");
 $("status").className=missing||limited?"alert":"";
 motors.forEach(([id])=>{
  const v=missing?0:100*s[id][frame];
  $(id).style.opacity=v?1:0;$(id).style.strokeDasharray=v+" "+(100-v);$(id).style.stroke=limited?"#bd5d1a":"#09857f";
  $("m"+id).textContent=missing?"—":v.toFixed(1)+"%";
 });
 readouts.forEach(([id,title,unit])=>{
   $("val"+id).textContent=missing?"—":(id==="scale"?(100*s[id][frame]).toFixed(1):s[id][frame].toFixed(2))+unit;
 });
 let curves=[[s.target,"#4e5b7b",[7,4],1.9],[s.roll,"#00837c",[],2.6],[s.estimate,"#d05731",[4,3],1.6]];
 if(key!=="normal"&&!run.stop) curves.unshift([lab.cases.normal.series.roll,"#b1bdc8",[],2]);
 graph("angles",curves,5);graph("rates",[[s.rate_ref,"#4e5b7b",[7,4],1.9],[s.gyro,"#00837c",[],1.8]],40);
}
function pause(){cancelAnimationFrame(raf);playing=false;$("play").textContent="播放"}
function select(id){
 pause();key=id;run=lab.cases[id];s=run.series;
 Object.keys(lab.cases).forEach(k=>$("tab"+k).setAttribute("aria-pressed",k===id));
 $("tip").textContent=run.tip;$("jump").textContent="定位到 "+run.seek.toFixed(2)+" 秒";
 $("ref").classList.toggle("hide",id==="normal"||!!run.stop);
 $("slider").max=s.roll.length-(run.stop?0:1);
 $("length").textContent=s.roll.length+" 点 · "+t(s.roll.length).toFixed(2)+" 秒"+(run.stop?" · 已中止":"");
 ["track","estimate","limited"].forEach(k=>$(k).textContent=run.stats[k].toFixed(3)+(k==="limited"?" s":"°"));
 render(run.seek/lab.dt);
}
function tick(now){
 render((now-start)*Number($("speed").value)/1000/lab.dt);
 if(frame>=Number($("slider").max))pause(); else raf=requestAnimationFrame(tick)
}
function sync(){start=performance.now()-1000*t(frame)/Number($("speed").value)}
$("play").onclick=()=>{
 if(playing){pause();return}if(frame>=Number($("slider").max))render(0);
 playing=true;$("play").textContent="暂停";sync();raf=requestAnimationFrame(tick);
};
$("reset").onclick=()=>{pause();render(0)};
$("jump").onclick=()=>{pause();render(run.seek/lab.dt)};
$("speed").onchange=sync;$("slider").oninput=e=>{pause();render(+e.target.value)};
for(const id of ["angles","rates"])$(id).onclick=e=>{pause();render((e.offsetX-pad)/($(id).clientWidth-pad-right)*lab.duration/lab.dt)};
window.addEventListener("resize",()=>render(frame));
select("normal");
</script></body></html>

