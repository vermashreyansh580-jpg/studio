// Procedural PBR-feel canvas textures for Roblox-style 3D places (no external downloads needed)
import * as THREE from '/toolkit/node_modules/three/build/three.module.js';

function mkCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return [c, c.getContext('2d')];
}

function texFrom(c, rx = 1, ry = 1) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.anisotropy = 4;
  return t;
}

export function brickTex(base = '#b85a43', mortar = '#d9ccb8', rx = 2, ry = 2) {
  const [c, ctx] = mkCanvas(256, 256);
  ctx.fillStyle = mortar;
  ctx.fillRect(0, 0, 256, 256);
  const bh = 32, bw = 64;
  for (let row = 0; row < 8; row++) {
    const off = (row % 2) * (bw / 2);
    for (let col = -1; col < 5; col++) {
      const shade = ((row * 7 + col * 13) % 5) * 6 - 12;
      ctx.fillStyle = shiftHex(base, shade);
      ctx.fillRect(col * bw + off + 3, row * bh + 3, bw - 6, bh - 6);
    }
  }
  return texFrom(c, rx, ry);
}

export function plasterTex(base = '#f2dfc4', rx = 2, ry = 2) {
  const [c, ctx] = mkCanvas(256, 256);
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 600; i++) {
    const x = (i * 73) % 256;
    const y = (i * 137) % 256;
    ctx.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.06)' : 'rgba(90,60,30,0.05)';
    ctx.fillRect(x, y, 8, 8);
  }
  // Subtle Roblox stud/panel seam grid
  ctx.strokeStyle = 'rgba(0,0,0,0.06)';
  ctx.lineWidth = 2;
  for (let x = 0; x < 256; x += 64) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 256); ctx.stroke(); }
  for (let y = 0; y < 256; y += 64) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(256, y); ctx.stroke(); }
  return texFrom(c, rx, ry);
}

export function cobblestoneTex(rx = 6, ry = 6) {
  const [c, ctx] = mkCanvas(256, 256);
  ctx.fillStyle = '#8b8d92';
  ctx.fillRect(0, 0, 256, 256);
  for (let row = 0; row < 8; row++) {
    const off = (row % 2) * 16;
    for (let col = -1; col < 9; col++) {
      const sh = ((row * 11 + col * 19) % 7) * 7 - 20;
      ctx.fillStyle = shiftHex('#c4bdb0', sh);
      ctx.beginPath();
      ctx.roundRect(col * 32 + off + 2, row * 32 + 2, 28, 28, 5);
      ctx.fill();
    }
  }
  return texFrom(c, rx, ry);
}

export function roadTex() {
  const [c, ctx] = mkCanvas(512, 512);
  ctx.fillStyle = '#383d46';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 1800; i++) {
    ctx.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.07)';
    ctx.fillRect((i * 97) % 512, (i * 53) % 512, 3, 3);
  }
  // Yellow dashed center stripes
  ctx.fillStyle = '#f5c33b';
  for (let y = 0; y < 512; y += 128) {
    ctx.fillRect(246, y + 18, 20, 74);
  }
  // Side white edge lines
  ctx.fillStyle = '#e8ecf2';
  ctx.fillRect(16, 0, 10, 512);
  ctx.fillRect(486, 0, 10, 512);
  return texFrom(c, 1, 6);
}

export function checkerFloorTex(c1 = '#efe8db', c2 = '#39465a', rx = 4, ry = 4) {
  const [c, ctx] = mkCanvas(256, 256);
  for (let y = 0; y < 4; y++) {
    for (let x = 0; x < 4; x++) {
      ctx.fillStyle = (x + y) % 2 === 0 ? c1 : c2;
      ctx.fillRect(x * 64, y * 64, 64, 64);
    }
  }
  return texFrom(c, rx, ry);
}

export function awningTex(c1 = '#d9483b', c2 = '#fff7ec', rx = 3, ry = 1) {
  const [c, ctx] = mkCanvas(256, 128);
  for (let x = 0; x < 256; x += 32) {
    ctx.fillStyle = (x / 32) % 2 === 0 ? c1 : c2;
    ctx.fillRect(x, 0, 32, 128);
  }
  return texFrom(c, rx, ry);
}

export function grassTex(rx = 6, ry = 6) {
  const [c, ctx] = mkCanvas(256, 256);
  ctx.fillStyle = '#5da449';
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 900; i++) {
    ctx.fillStyle = i % 3 === 0 ? '#6eb854' : '#4e913d';
    ctx.fillRect((i * 89) % 256, (i * 47) % 256, 6, 12);
  }
  return texFrom(c, rx, ry);
}

export function signTex(text, sub = '', bg = '#1e2738', fg = '#ffdc52', border = '#f5a623', w = 512, h = 192) {
  const [c, ctx] = mkCanvas(w, h);
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, w, h);
  ctx.strokeStyle = border;
  ctx.lineWidth = 14;
  ctx.strokeRect(7, 7, w - 14, h - 14);
  ctx.fillStyle = fg;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `900 ${sub ? 68 : 78}px sans-serif`;
  ctx.fillText(text, w / 2, sub ? h * 0.42 : h * 0.52);
  if (sub) {
    ctx.fillStyle = '#ffffff';
    ctx.font = '700 32px monospace';
    ctx.fillText(sub, w / 2, h * 0.77);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function heightChartTex() {
  const [c, ctx] = mkCanvas(256, 1024);
  ctx.fillStyle = '#fff5dc';
  ctx.fillRect(0, 0, 256, 1024);
  ctx.strokeStyle = '#334155';
  ctx.lineWidth = 12;
  ctx.strokeRect(6, 6, 244, 1012);
  ctx.fillStyle = '#d93838';
  ctx.fillRect(12, 12, 232, 92);
  ctx.fillStyle = '#fff';
  ctx.textAlign = 'center';
  ctx.font = '900 36px sans-serif';
  ctx.fillText('LIE METER', 128, 70);

  const labels = ['120 FT', '90 FT', '60 FT', '30 FT', '10 FT', '5 FT'];
  for (let i = 0; i < 18; i++) {
    const y = 140 + i * 48;
    ctx.fillStyle = i % 3 === 0 ? '#111827' : '#64748b';
    ctx.fillRect(18, y, i % 3 === 0 ? 78 : 42, 6);
    if (i % 3 === 0) {
      const lbl = labels[i / 3];
      ctx.font = '900 34px monospace';
      ctx.textAlign = 'left';
      ctx.fillStyle = i === 0 ? '#dc2626' : '#1e293b';
      ctx.fillText(lbl, 106, y + 12);
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function windowTex() {
  const [c, ctx] = mkCanvas(128, 128);
  const g = ctx.createLinearGradient(0, 0, 128, 128);
  g.addColorStop(0, '#ffe8b0');
  g.addColorStop(0.55, '#ffd080');
  g.addColorStop(1, '#c58f55');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  ctx.fillStyle = 'rgba(255,255,255,0.35)';
  ctx.beginPath(); ctx.moveTo(12, 0); ctx.lineTo(48, 0); ctx.lineTo(0, 64); ctx.lineTo(0, 28); ctx.fill();
  ctx.strokeStyle = '#f8f5ef';
  ctx.lineWidth = 10;
  ctx.strokeRect(5, 5, 118, 118);
  ctx.beginPath(); ctx.moveTo(64, 0); ctx.lineTo(64, 128); ctx.moveTo(0, 64); ctx.lineTo(128, 64); ctx.stroke();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function shiftHex(hex, amt) {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.max(0, Math.min(255, ((n >> 16) & 255) + amt));
  const g = Math.max(0, Math.min(255, ((n >> 8) & 255) + amt));
  const b = Math.max(0, Math.min(255, (n & 255) + amt));
  return `rgb(${r},${g},${b})`;
}
