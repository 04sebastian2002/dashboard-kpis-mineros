/*
 * Genera las 7 imágenes de fondo del dashboard (estilo "centro de control minero").
 * Cada fondo trae: menú lateral con la página activa resaltada, encabezado con el
 * título de la página, curvas de nivel, bancos del tajo y pie de página.
 *
 * Uso (desde esta carpeta):
 *   npm install
 *   node generar_fondos.js
 *
 * Salida: powerbi/fondos/<n>-<pagina>.png (2560 x 1440, para una página 16:9 de 1280 x 720)
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const RAIZ = path.resolve(__dirname, '..', '..');
const SALIDA = path.join(RAIZ, 'powerbi', 'fondos');
const FUENTES = path.join(__dirname, 'node_modules', '@fontsource');

const fuente = (familia, archivo) =>
  'data:font/woff2;base64,' +
  fs.readFileSync(path.join(FUENTES, familia, 'files', archivo)).toString('base64');

const css = `
@font-face{font-family:Barlow;font-weight:500;src:url(${fuente('barlow', 'barlow-latin-500-normal.woff2')})}
@font-face{font-family:Barlow;font-weight:600;src:url(${fuente('barlow', 'barlow-latin-600-normal.woff2')})}
@font-face{font-family:BarlowC;font-weight:600;src:url(${fuente('barlow-condensed', 'barlow-condensed-latin-600-normal.woff2')})}
@font-face{font-family:BarlowC;font-weight:700;src:url(${fuente('barlow-condensed', 'barlow-condensed-latin-700-normal.woff2')})}
@font-face{font-family:Mono;font-weight:500;src:url(${fuente('jetbrains-mono', 'jetbrains-mono-latin-500-normal.woff2')})}
@font-face{font-family:Mono;font-weight:600;src:url(${fuente('jetbrains-mono', 'jetbrains-mono-latin-600-normal.woff2')})}
*{box-sizing:border-box}
body{margin:0;width:1280px;height:720px;overflow:hidden;font-family:Barlow,sans-serif}
`;

// Íconos (trazos simples, 24x24)
const ICONOS = {
  resumen: '<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>',
  mercado: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  produccion: '<path d="M3 20h18"/><path d="M5 20l2.5-4h9L19 20"/><path d="M7.5 16L10 12h4l2.5 4"/><circle cx="12" cy="7" r="2.5"/>',
  equipos: '<path d="M2 15h12V8H9l-3 4H2z"/><path d="M14 10h4l4 5h-8"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
  costos: '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.6-1-1.7-1.5-3-1.5-1.7 0-3 .9-3 2s1.3 1.7 3 2 3 .9 3 2-1.3 2-3 2c-1.3 0-2.4-.5-3-1.5"/><path d="M12 6v12"/>',
  seguridad: '<path d="M4 16a8 8 0 0116 0"/><path d="M2 16h20v2.5H2z"/><path d="M12 8V5"/>',
  peru: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
};

const PAGINAS = [
  { id: 'resumen', menu: 'Resumen', titulo: 'Resumen ejecutivo', sub: 'Producción, costos, mercado y seguridad de un vistazo' },
  { id: 'mercado', menu: 'Mercado', titulo: 'Mercado de metales', sub: 'Cotizaciones internacionales mensuales · fuente BCRP' },
  { id: 'produccion', menu: 'Producción', titulo: 'Producción y planta', sub: 'Mineral procesado, ley, recuperación y cobre fino por fase' },
  { id: 'equipos', menu: 'Flota', titulo: 'Equipos y mantenimiento', sub: 'Disponibilidad, utilización, OEE y confiabilidad de la flota' },
  { id: 'costos', menu: 'Costos', titulo: 'Costos y margen', sub: 'Costo cash, C1 y estructura de costos de la operación' },
  { id: 'seguridad', menu: 'Seguridad', titulo: 'Seguridad y ESG', sub: 'Índices de seguridad, agua, energía y emisiones' },
  { id: 'peru', menu: 'Perú', titulo: 'Perú en el mundo', sub: 'Indicadores mineros comparados · fuente Banco Mundial' },
];

// Posición de los botones del menú (la guía usa estas medidas para los botones de navegación)
const MENU = { x: 6, y0: 84, alto: 68, paso: 76, ancho: 68 };

function html(pagina) {
  const items = PAGINAS.map((p, i) => {
    const activo = p.id === pagina.id;
    const top = MENU.y0 + i * MENU.paso;
    return `
      <div style="position:absolute;left:${MENU.x}px;top:${top}px;width:${MENU.ancho}px;height:${MENU.alto}px;border-radius:12px;
        display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;
        ${activo ? 'background:linear-gradient(180deg,rgba(224,160,106,.24),rgba(224,160,106,.08));border:1px solid rgba(224,160,106,.45);color:#F2C7A0;' : 'color:#8C9BA8;'}
        font-size:11px;font-weight:${activo ? 600 : 500}">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICONOS[p.id]}</svg>
        ${p.menu}
        ${activo ? '<div style="position:absolute;left:-6px;top:18px;width:3px;height:32px;border-radius:2px;background:#E0A06A"></div>' : ''}
      </div>`;
  }).join('');

  const n = PAGINAS.indexOf(pagina) + 1;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>
  <div style="position:absolute;inset:0;background:
      radial-gradient(900px 460px at 82% -12%, rgba(184,115,51,.22), rgba(14,20,24,0) 62%),
      radial-gradient(760px 420px at 4% 112%, rgba(47,90,120,.24), rgba(14,20,24,0) 62%),
      #0E1418"></div>

  <svg style="position:absolute;inset:0" width="1280" height="720" viewBox="0 0 1280 720">
    <g fill="none" stroke="#B87333" stroke-opacity=".075" stroke-width="1.1">
      <path d="M860 -40 C1050 30 1160 110 1320 80"/><path d="M825 -20 C1020 70 1150 160 1320 135"/>
      <path d="M790 0 C990 110 1140 205 1320 190"/><path d="M755 28 C960 150 1130 250 1320 245"/>
      <path d="M720 56 C930 190 1120 295 1320 300"/><path d="M685 86 C900 230 1110 340 1320 355"/>
      <path d="M650 116 C870 270 1100 385 1320 410"/><path d="M615 146 C840 310 1090 430 1320 465"/>
      <path d="M40 590 C200 555 330 640 500 632 C650 625 760 690 900 770"/>
      <path d="M40 632 C190 598 330 684 500 676 C640 670 740 726 860 780"/>
      <path d="M40 674 C180 642 330 728 500 720 C630 716 720 760 820 790"/>
    </g>
  </svg>

  <!-- Menú lateral -->
  <div style="position:absolute;left:0;top:0;width:80px;height:720px;background:rgba(7,11,14,.78);border-right:1px solid rgba(224,160,106,.16)"></div>
  <div style="position:absolute;left:16px;top:16px;width:48px;height:48px;border-radius:13px;
      background:linear-gradient(135deg,#F0B27A 0%,#B87333 45%,#6E3F1A 100%);box-shadow:0 6px 18px rgba(184,115,51,.35);
      display:flex;align-items:center;justify-content:center">
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#120C07" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M2 19h20"/><path d="M4 19l3-4h10l3 4"/><path d="M7 15l2-3h6l2 3"/><path d="M9 12l1.5-2.5h3L15 12"/></svg>
  </div>
  ${items}
  <div style="position:absolute;left:0;width:80px;bottom:14px;text-align:center;font-family:Mono;font-size:9px;line-height:1.5;color:#5F7080">CERRO<br>ANDINO</div>

  <!-- Encabezado -->
  <div style="position:absolute;left:80px;right:0;top:0;height:84px;border-bottom:1px solid rgba(224,160,106,.16)"></div>
  <svg style="position:absolute;left:80px;top:0" width="1200" height="84" viewBox="0 0 1200 84">
    <defs><linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="#B87333" stop-opacity="0"/><stop offset=".55" stop-color="#B87333" stop-opacity=".26"/><stop offset="1" stop-color="#B87333" stop-opacity=".04"/></linearGradient></defs>
    <path d="M470 84 L505 84 L505 74 L545 74 L545 64 L585 64 L585 54 L635 54 L635 44 L705 44 L705 54 L755 54 L755 64 L795 64 L795 74 L835 74 L835 84 Z" fill="url(#b)"/>
    <path d="M505 74 L545 74 L545 64 L585 64 L585 54 L635 54 L635 44 L705 44 L705 54 L755 54 L755 64 L795 64 L795 74 L835 74" fill="none" stroke="#E0A06A" stroke-opacity=".42" stroke-width="1.1"/>
  </svg>
  <div style="position:absolute;left:104px;top:14px;display:flex;align-items:center;gap:9px;font-family:Mono;font-size:10.5px;font-weight:600;letter-spacing:.14em;color:#E0A06A">
    <span style="width:7px;height:7px;border-radius:50%;background:#6FCF97;box-shadow:0 0 9px rgba(111,207,151,.85)"></span>
    MINA CERRO ANDINO · TAJO ABIERTO · PERÚ &nbsp;<span style="color:#5F7080">/ ${String(n).padStart(2, '0')}</span>
  </div>
  <div style="position:absolute;left:104px;top:30px;font-family:BarlowC;font-weight:700;font-size:32px;line-height:1;color:#F5F7F9;letter-spacing:.01em">${pagina.titulo}</div>
  <div style="position:absolute;left:105px;top:64px;font-size:12px;font-weight:500;color:#8C9BA8">${pagina.sub}</div>

  <!-- Pie -->
  <div style="position:absolute;left:104px;right:24px;bottom:8px;display:flex;justify-content:space-between;font-family:Mono;font-size:9px;letter-spacing:.06em;color:#5F7080">
    <span>OPERACIÓN SIMULADA CON FINES DEMOSTRATIVOS · PRECIOS: BCRP · PAÍSES: BANCO MUNDIAL</span>
    <span>github.com/04sebastian2002/dashboard-kpis-mineros</span>
  </div>
  </body></html>`;
}

(async () => {
  fs.mkdirSync(SALIDA, { recursive: true });
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2 });
  for (const [i, p] of PAGINAS.entries()) {
    await pagina.setContent(html(p), { waitUntil: 'load' });
    await pagina.evaluate(() => document.fonts.ready);
    const archivo = path.join(SALIDA, `${i + 1}-${p.id}.png`);
    await pagina.screenshot({ path: archivo });
    console.log('ok', path.relative(RAIZ, archivo));
  }
  await navegador.close();
})();
