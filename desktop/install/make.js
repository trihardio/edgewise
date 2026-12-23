// Draws the Mac install window (D-230): `node desktop/install/make.js` writes background.svg here (the ground of the .dmg window,
// Finder puts the two real icons on it) and docs/images/install-mac.svg (the README's moving picture of the same window).
// Colours: ui/src/styles/tokens.css. After a change, rebuild background.tiff with the commands in desktop/README.md.
const fs = require('fs');
const path = require('path');

const W = 660, H = 440, Y = 184, FROM = 170, TO = 490, ICON = 104; // the icon places are also in window.applescript
const SANS = "-apple-system, 'SF Pro Text', 'Segoe UI', Roboto, sans-serif", MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, monospace";
const text = (x, y, s, size, fill, more = '') => `<text x="${x}" y="${y}" font-size="${size}" fill="${fill}" font-family="${SANS}" ${more}>${s}</text>`;

// Many paths that end in one point: the product mark, stretched from Lemma to the folder.
let seed = 11;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const N = 19, STEP = 12;
const lines = Array.from({ length: N }, (_, i) => {
  const start = Y + ((i - (N - 1) / 2) / (N / 2)) * 104, a = rnd() * 6, b = rnd() * 6;
  let jitter = 0, d = '';
  for (let x = -STEP; x <= TO; x += STEP) {
    const t = Math.max(0, x / TO), pull = 1 - t * t * (3 - 2 * t); // how far it still is from the point
    jitter = jitter * 0.72 + (rnd() - 0.5) * 11;
    d += `${d ? 'L' : 'M'}${x} ${(Y + (start - Y) * pull + (Math.sin(x / 47 + a) * 7 + Math.sin(x / 23 + b) * 3 + jitter) * pull).toFixed(1)}`;
  }
  const white = i % 5 === 2;
  return `<path d="${d}L${TO} ${Y}" stroke="${white ? '#f4f0f0' : '#ff5c6c'}" stroke-opacity="${(white ? 0.6 : 0.28 + rnd() * 0.5).toFixed(2)}"/>`;
}).join('');

const STEPS = [['1', 'Drag', ['Lemma onto the', 'Applications folder']], ['2', 'Open', ['Applications, then', 'double-click Lemma']],
  ['3', 'First time only', ['Click Done. Then System Settings,', 'Privacy &amp; Security, Open Anyway']]];
const XS = [0, 178, 356, W];
const panes = STEPS.map(([n, head, body], i) => `${i ? `<path d="M${XS[i] + 0.5} 334V${H}" stroke="#383335"/>` : ''}
  <text x="${XS[i] + 20}" y="365" font-size="13" fill="#ff5c6c" font-family="${MONO}">${n}</text>${text(XS[i] + 38, 365, head, 13, '#f4f0f0', 'font-weight="600"')}
  ${body.map((l, k) => text(XS[i] + 38, 386 + k * 17, l, 12.5, '#d3cccd')).join('')}`).join('');

// Finder writes the names in black or white, by the Mac's light or dark mode: this grey carries both.
const plate = (x) => `<rect x="${x - 56}" y="${Y + ICON / 2 + 4}" width="112" height="22" fill="#837b7e"/>`;
const ground = `<rect width="${W}" height="${H}" fill="#09090a"/>
  <g fill="none" stroke-width="1.3" stroke-linejoin="round" mask="url(#fade)">${lines}</g>
  <rect width="${W}" height="62" fill="#09090a"/><path d="M0 61.5H${W}" stroke="#383335"/>
  <g transform="translate(18 19)" fill="none" stroke="#ff5c6c" stroke-width="1.8" stroke-linecap="round"><path d="M3 4.5C10 4.5 11 12 18 12M3 12h15M3 19.5C10 19.5 11 12 18 12"/><circle cx="19.2" cy="12" r="2.6" fill="#ff5c6c" stroke="none"/></g>
  ${text(54, 37, 'Drag Lemma onto Applications', 17, '#f4f0f0', 'font-weight="600"')}
  <rect y="334" width="${W}" height="${H - 334}" fill="#0e0d0e"/><path d="M0 333.5H${W}" stroke="#383335"/>${panes}
  <rect x="${W / 2 - 22}" y="${Y - 22}" width="44" height="44" fill="#ff5c6c"/>
  <path d="M${W / 2 - 9} ${Y}h17m-7 -7l7 7l-7 7" fill="none" stroke="#09090a" stroke-width="2.4" stroke-linecap="square"/>
  ${plate(FROM)}${plate(TO)}`;
const defs = `<linearGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".22" stop-color="#fff"/></linearGradient>
  <mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="url(#g)"/></mask>`;

fs.writeFileSync(path.join(__dirname, 'background.svg'),
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${defs}</defs>${ground}</svg>\n`);

const k = ICON / 1024;
const lemma = `<g transform="translate(${-ICON / 2} ${-ICON / 2}) scale(${k})"><rect x="100" y="100" width="824" height="824" rx="185" fill="#0F1226" stroke="#383335" stroke-width="10"/><circle cx="512" cy="512" r="190" fill="#F2A7A3"/></g>`;
const folder = `<path d="M-42 -26q0 -8 8 -8h20q4 0 7 4l4 5h37q8 0 8 8v43q0 8 -8 8h-68q-8 0 -8 -8z" fill="#4d9fd6"/><path d="M-42 -12h84v38q0 8 -8 8h-68q-8 0 -8 -8z" fill="#74bdec"/>
  <path d="M-11 22L0 0L11 22M-7 15H7" fill="none" stroke="#2f7fb5" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>`;
const name = (x, s) => text(x, Y + ICON / 2 + 19.5, s, 13, '#09090a', 'text-anchor="middle"');
const BAR = 30, S = 10; // title bar, room around the window
fs.writeFileSync(path.join(__dirname, '..', '..', 'docs', 'images', 'install-mac.svg'),
  `<svg xmlns="http://www.w3.org/2000/svg" width="${W + 2 * S}" height="${H + BAR + 2 * S}" viewBox="${-S} ${-BAR - S} ${W + 2 * S} ${H + BAR + 2 * S}" role="img" aria-label="Drag the Lemma icon onto the Applications folder">
<defs>${defs}<clipPath id="w"><rect y="${-BAR}" width="${W}" height="${H + BAR}" rx="10"/></clipPath></defs>
<style>
  .drag { animation: drag 5s cubic-bezier(.6, 0, .2, 1) infinite; transform: translate(${FROM}px, ${Y}px); }
  .ghost { opacity: .32; } .hit { opacity: 0; animation: hit 5s linear infinite; }
  @keyframes drag { 0%, 14% { transform: translate(${FROM}px, ${Y}px); opacity: 1 } 56%, 66% { transform: translate(${TO}px, ${Y}px) scale(1); opacity: 1 }
    74% { transform: translate(${TO}px, ${Y}px) scale(.3); opacity: 0 } 75%, 86% { transform: translate(${FROM}px, ${Y}px); opacity: 0 } 94%, 100% { transform: translate(${FROM}px, ${Y}px); opacity: 1 } }
  @keyframes hit { 0%, 48% { opacity: 0 } 54%, 72% { opacity: 1 } 80%, 100% { opacity: 0 } }
  @media (prefers-reduced-motion: reduce) { .drag, .hit { animation: none } }
</style>
<g clip-path="url(#w)"><rect y="${-BAR}" width="${W}" height="${BAR}" fill="#141314"/>
  <circle cx="18" cy="${-BAR / 2}" r="6" fill="#ff5f57"/><circle cx="38" cy="${-BAR / 2}" r="6" fill="#febc2e"/><circle cx="58" cy="${-BAR / 2}" r="6" fill="#28c840"/>
  ${text(W / 2, -BAR / 2 + 4.5, 'Lemma', 13, '#d3cccd', 'text-anchor="middle" font-weight="600"')}
  ${ground}
  <rect class="hit" x="${TO - 60}" y="${Y - 56}" width="120" height="140" fill="none" stroke="#ff5c6c" stroke-width="2"/>
  <g transform="translate(${TO} ${Y})">${folder}</g>${name(FROM, 'Lemma')}${name(TO, 'Applications')}
  <g class="ghost" transform="translate(${FROM} ${Y})">${lemma}</g>
  <g class="drag">${lemma}<path d="M14 12v27l6.500 -6l4.500 10l5 -2.200l-4.500 -9.800h9z" fill="#09090a" stroke="#f4f0f0" stroke-width="1.8" stroke-linejoin="round"/></g>
</g><rect y="${-BAR}" width="${W}" height="${H + BAR}" rx="10" fill="none" stroke="#383335"/></svg>\n`);
