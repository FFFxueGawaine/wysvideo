// ===== 区间测速（样片第 n 句 = 正片第 n+9 句）=====
const X=t=>200+t*440, Y=s=>600-s*105, f=t=>t*t;
$('axes').innerHTML=`<line x1="170" y1="600" x2="1200" y2="600" stroke="#1f2430" stroke-width="3" marker-end="url(#ah)"/><line x1="200" y1="630" x2="200" y2="110" stroke="#1f2430" stroke-width="3" marker-end="url(#ah)"/>`
 +`<text x="1190" y="640" font-family="Times New Roman" font-style="italic" font-size="32">t</text><text x="168" y="130" font-family="Times New Roman" font-style="italic" font-size="32">s</text>`
 +K(1180,580,'时间','#7a7f8c','end',24)+K(215,150,'路程','#7a7f8c','start',24)+`<text x="185" y="630" font-family="Times New Roman" font-size="26" fill="#7a7f8c">0</text>`
 +[1,2].map(v=>`<line x1="${X(v)}" y1="594" x2="${X(v)}" y2="606" stroke="#1f2430" stroke-width="2"/><text x="${X(v)}" y="632" text-anchor="middle" font-family="Times New Roman" font-size="26" fill="#7a7f8c">${v}</text>`).join('')
 +`<line x1="${X(0.25)}" y1="${Y(3.9)}" x2="${X(0.25)+44}" y2="${Y(3.9)}" stroke="#2b6cb0" stroke-width="4"/><text x="${X(0.25)+58}" y="${Y(3.9)+10}" font-family="Times New Roman" font-style="italic" font-size="30" fill="#2b6cb0">s = f(t) = t²</text>`;
{let d='';for(let i=0;i<=120;i++){const t=2.15*i/120;d+=(i?'L':'M')+X(t).toFixed(1)+' '+Y(f(t)).toFixed(1)+' ';}$('crv').setAttribute('d',d);}
$('car').innerHTML=`<rect x="-26" y="-20" width="52" height="22" rx="7" fill="#d64545"/><rect x="-14" y="-32" width="28" height="14" rx="5" fill="#d64545"/><circle cx="-14" cy="4" r="7" fill="#1f2430"/><circle cx="14" cy="4" r="7" fill="#1f2430"/>`;
$('p0').innerHTML=`<circle cx="${X(1)}" cy="${Y(1)}" r="10" fill="#1f2430"/>`+K(X(1)-16,Y(1)-20,'入口','#1f2430','end',30);
$('p1').innerHTML=`<circle r="10" fill="#d64545"/><text id="p1t" x="16" y="-16" font-family="KaiTi" font-weight="700" font-size="30" fill="#d64545" stroke="#fbfaf6" stroke-width="7" paint-order="stroke">出口</text>`;
$('brk').innerHTML=`<line x1="${X(1)}" y1="${Y(1)}" x2="${X(2)}" y2="${Y(1)}" stroke="#2f855a" stroke-width="4" stroke-dasharray="8 6"/><line x1="${X(2)}" y1="${Y(1)}" x2="${X(2)}" y2="${Y(4)}" stroke="#b7791f" stroke-width="4" stroke-dasharray="8 6"/>`
 +K(X(1.5),Y(1)+38,'Δt：这段时间','#2f855a')+K(X(2)+16,Y(2.5),'Δs：这段路','#b7791f','start');
{const cx=1570,cy=420;$('corner').innerHTML=`<rect x="1300" y="120" width="540" height="270" rx="10" fill="#fffdf8" stroke="rgba(31,36,48,.18)" stroke-width="1.5"/>`
 +`<line x1="1330" y1="${cy-60}" x2="1810" y2="${cy-60}" stroke="#7a7f8c" stroke-width="2"/><path d="M1400 ${cy-230} L${cx} ${cy-60} L1740 ${cy-230}" fill="none" stroke="#2b6cb0" stroke-width="6"/>`
 +`<circle cx="${cx}" cy="${cy-60}" r="9" fill="#d64545"/>`+K(1320,160,'尖角：s = |t|','#2b6cb0','start',28)
 +K(1440,cy-150,'左边斜率 −1','#d64545','middle',26)+K(1700,cy-150,'右边斜率 1','#d64545','middle',26)+K(cx,cy-20,'不一样 → 不可导','#d64545','middle',28);}
const SEC=$('sec'),P1=$('p1'),SL=$('slab'),CAR=$('car'),TAN=$('tan');
TAN.setAttribute('x1',X(0.3));TAN.setAttribute('y1',Y(2*0.3-1));TAN.setAttribute('x2',X(2.2));TAN.setAttribute('y2',Y(2*2.2-1));
const K1=[[at('15:.3'),0],[at('16:.32'),0],[at('16:.47'),1],[at('16:.56'),1],[at('16:.73'),2],[at('17:.3'),2],[at('17:.9'),3]];
const lg=t=>{if(t<=K1[0][0])return 0;for(let i=1;i<K1.length;i++){if(t<=K1[i][0]){const a=K1[i-1],b=K1[i];return a[1]+(b[1]-a[1])*eio((t-a[0])/Math.max(.01,b[0]-a[0]));}}return 3;};
const C0=at('10:.5'),C1=at('10:.98');
HOOKS.push(t=>{
 {const u=2.05*eio((t-C0)/(C1-C0)),a=Math.atan(2*u*105/440)*180/Math.PI;CAR.setAttribute('transform',`translate(${X(u).toFixed(1)},${(Y(f(u))-8).toFixed(1)}) rotate(${(-a).toFixed(1)})`);}
 {const dt=Math.pow(10,-lg(t)),t1=1+dt,m=2+dt;
  P1.setAttribute('transform',`translate(${X(t1).toFixed(1)},${Y(f(t1)).toFixed(1)})`);$('p1t').style.opacity=dt>0.2?1:0;
  const xa=0.3,xb=2.2;SEC.setAttribute('x1',X(xa));SEC.setAttribute('y1',Y(1+m*(xa-1)));SEC.setAttribute('x2',X(xb));SEC.setAttribute('y2',Y(1+m*(xb-1)));
  SL.setAttribute('x',X(1.2));SL.setAttribute('y',Y(1+m*0.2)-48);SL.setAttribute('text-anchor','end');SL.textContent=`割线斜率 = ${m<2.0005?'2.00':m.toFixed(2)}`;}
});
