// 例子图：初始图形直接写 innerHTML；逐帧变化放进 HOOKS.push(t => …)。可用 at('句号:比例')、cl、ease、eio、K(手写字)、$
{
  const X = x => 200 + x * 440, Y = y => 640 - y * 105, f = x => x * x;
  $('axes').innerHTML = `<line x1="170" y1="640" x2="1200" y2="640" stroke="#1f2430" stroke-width="3" marker-end="url(#ah)"/><line x1="200" y1="670" x2="200" y2="150" stroke="#1f2430" stroke-width="3" marker-end="url(#ah)"/>`
    + K(1180, 620, '横轴', '#7a7f8c', 'end', 24) + K(215, 190, '纵轴', '#7a7f8c', 'start', 24);
  let d = ''; for (let i = 0; i <= 100; i++) { const x = 2.1 * i / 100; d += (i ? 'L' : 'M') + X(x).toFixed(1) + ' ' + Y(f(x)).toFixed(1) + ' '; }
  $('crv').setAttribute('d', d);
  $('dot').innerHTML = `<circle r="11" fill="#d64545"/>`;
  const T0 = at('7:.2'), T1 = at('7:.9');
  HOOKS.push(t => { const x = 2 - 1.0 * eio((t - T0) / (T1 - T0)); $('dot').setAttribute('transform', `translate(${X(x)},${Y(f(x))})`); $('dot').style.opacity = t > at('6:.5') ? 1 : 0; });
}
