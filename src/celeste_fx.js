const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const smooth = (a, b, x) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};

export class CelesteFX {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.w = 1280;
    this.h = 720;
    this.motes = [];
    this.outroDust = [];
    let seed = 20261127;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    };
    const hues = ['138,238,255', '96,158,255', '166,132,255'];
    for (let i = 0; i < 72; i++) {
      this.motes.push({
        x: rand(),
        y: rand(),
        r: 0.9 + rand() * 2.1,
        spdY: 0.013 + rand() * 0.024,
        spdX: (rand() - 0.5) * 0.016,
        phase: rand() * Math.PI * 2,
        tw: 1.5 + rand() * 2.5,
        star: rand() > 0.58,
        hue: hues[i % hues.length],
      });
    }
    for (let i = 0; i < 52; i++) {
      this.outroDust.push({
        x: 0.14 + rand() * 0.78,
        y0: 0.20 + rand() * 0.70,
        lift: 0.14 + rand() * 0.26,
        drift: (rand() - 0.5) * 0.08,
        delay: rand() * 0.90,
        dur: 1.65 + rand() * 0.95,
        r: 0.8 + rand() * 2.0,
        star: rand() > 0.55,
      });
    }
    this.resize();
    window.addEventListener('resize', () => this.resize());
  }

  resize() {
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.w = Math.max(1, this.canvas.clientWidth || window.innerWidth);
    this.h = Math.max(1, this.canvas.clientHeight || window.innerHeight);
    this.canvas.width = Math.round(this.w * this.dpr);
    this.canvas.height = Math.round(this.h * this.dpr);
  }

  imgToScreen(nx, ny, px = 0, py = 0) {
    const imgAspect = 16 / 9;
    const viewAspect = this.w / this.h;
    let drawW, drawH, offX, offY;
    if (viewAspect > imgAspect) {
      drawW = this.w * 1.06;
      drawH = drawW / imgAspect;
      offX = (this.w - drawW) * 0.65;
      offY = (this.h - drawH) * 0.44;
    } else {
      drawH = this.h * 1.06;
      drawW = drawH * imgAspect;
      offX = (this.w - drawW) * 0.65;
      offY = (this.h - drawH) * 0.44;
    }
    return [offX + nx * drawW + px, offY + ny * drawH + py];
  }

  drawStarFlare(cx, cy, radius, intensity, anamorphic = 0, angle = 0) {
    if (intensity <= 0.004) return;
    const ctx = this.ctx;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';

    const halo = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius * 1.18);
    halo.addColorStop(0, `rgba(255,255,255,${clamp(intensity * 0.92)})`);
    halo.addColorStop(0.16, `rgba(148,236,255,${clamp(intensity * 0.68)})`);
    halo.addColorStop(0.42, `rgba(110,132,255,${clamp(intensity * 0.30)})`);
    halo.addColorStop(1, 'rgba(30,40,145,0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(cx, cy, radius * 1.18, 0, Math.PI * 2);
    ctx.fill();

    ctx.translate(cx, cy);
    ctx.rotate(angle);
    const drawSpike = (len, thick, alpha) => {
      const g = ctx.createLinearGradient(-len, 0, len, 0);
      g.addColorStop(0, 'rgba(118,168,255,0)');
      g.addColorStop(0.42, `rgba(165,232,255,${clamp(alpha * 0.58)})`);
      g.addColorStop(0.5, `rgba(255,255,255,${clamp(alpha)})`);
      g.addColorStop(0.58, `rgba(165,232,255,${clamp(alpha * 0.58)})`);
      g.addColorStop(1, 'rgba(118,168,255,0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(-len, 0);
      ctx.quadraticCurveTo(0, -thick, len, 0);
      ctx.quadraticCurveTo(0, thick, -len, 0);
      ctx.fill();
    };
    drawSpike(radius * 1.42, Math.max(2.5, radius * 0.056), intensity * 0.95);
    ctx.rotate(Math.PI / 2);
    drawSpike(radius * 1.62, Math.max(2.5, radius * 0.056), intensity * 0.98);
    ctx.rotate(Math.PI / 4);
    drawSpike(radius * 0.54, Math.max(1.4, radius * 0.024), intensity * 0.44);
    ctx.rotate(Math.PI / 2);
    drawSpike(radius * 0.54, Math.max(1.4, radius * 0.024), intensity * 0.44);
    ctx.restore();

    if (anamorphic > 0.01) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      const bw = this.w * 0.98;
      const bh = Math.max(3, radius * 0.068);
      const ag = ctx.createLinearGradient(cx - bw * 0.5, cy, cx + bw * 0.5, cy);
      ag.addColorStop(0, 'rgba(115,120,255,0)');
      ag.addColorStop(0.32, `rgba(128,214,255,${clamp(anamorphic * 0.36)})`);
      ag.addColorStop(0.5, `rgba(255,255,255,${clamp(anamorphic * 0.95)})`);
      ag.addColorStop(0.68, `rgba(155,130,255,${clamp(anamorphic * 0.36)})`);
      ag.addColorStop(1, 'rgba(115,120,255,0)');
      ctx.fillStyle = ag;
      ctx.fillRect(cx - bw * 0.5, cy - bh * 0.5, bw, bh);
      ctx.restore();
    }
  }

  drawOrbitalRing(cx, cy, rx, ry, rot, alpha) {
    if (alpha <= 0.01) return;
    const ctx = this.ctx;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    ctx.translate(cx, cy);
    ctx.rotate(rot);
    ctx.strokeStyle = `rgba(142,226,255,${clamp(alpha)})`;
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  drawOutroDispersion(t, px, py) {
    if (t < 10.20 || t > 13.40) return;
    const ctx = this.ctx;
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';

    const sp = clamp((t - 10.20) / 1.95);
    if (sp < 1) {
      const exhale = Math.sin(sp * Math.PI) * (1 - sp * 0.45);
      const [bx, by] = this.imgToScreen(0.496, 0.328, px, py);
      const bw = this.w * (0.45 + sp * 0.68);
      const bh = Math.max(2, this.h * (0.018 * (1 - sp * 0.6)));
      const g = ctx.createLinearGradient(bx - bw * 0.5, by, bx + bw * 0.5, by);
      g.addColorStop(0, 'rgba(120,160,255,0)');
      g.addColorStop(0.35, `rgba(150,226,255,${clamp(exhale * 0.18)})`);
      g.addColorStop(0.5, `rgba(240,252,255,${clamp(exhale * 0.36)})`);
      g.addColorStop(0.65, `rgba(155,135,255,${clamp(exhale * 0.18)})`);
      g.addColorStop(1, 'rgba(120,160,255,0)');
      ctx.fillStyle = g;
      ctx.fillRect(bx - bw * 0.5, by - bh * 0.5, bw, bh);
    }

    for (const s of this.outroDust) {
      const dp = clamp((t - 10.20 - s.delay) / s.dur);
      if (dp <= 0 || dp >= 1) continue;
      const a = Math.sin(dp * Math.PI) * Math.pow(1 - dp, 0.6) * 0.74;
      const easeUp = 1 - Math.pow(1 - dp, 2.2);
      const sx = (s.x + s.drift * easeUp) * this.w + px * 0.35;
      const sy = (s.y0 - s.lift * easeUp) * this.h + py * 0.35;
      if (s.star) {
        const d = s.r * 3.5;
        ctx.strokeStyle = `rgba(182,238,255,${a.toFixed(3)})`;
        ctx.lineWidth = 0.95;
        ctx.beginPath();
        ctx.moveTo(sx - d, sy); ctx.lineTo(sx + d, sy);
        ctx.moveTo(sx, sy - d); ctx.lineTo(sx, sy + d);
        ctx.stroke();
      }
      ctx.fillStyle = `rgba(220,244,255,${a.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(sx, sy, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  render(t, smx, smy, fadeOut = 0) {
    const ctx = this.ctx;
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    ctx.clearRect(0, 0, this.w, this.h);

    const px = -smx * 12;
    const py = -smy * 8;
    const flareKeep = 1 - fadeOut * 0.84;

    // 1. Drifting Gemini astral star motes
    const moteAlpha = smooth(1.3, 3.5, t) * (0.82 - fadeOut * 0.38);
    if (moteAlpha > 0.01) {
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      for (const m of this.motes) {
        const x = ((m.x + t * m.spdX) % 1 + 1) % 1 * this.w + px * 0.6;
        const y = ((m.y - t * m.spdY) % 1 + 1) % 1 * this.h + py * 0.6;
        const tw = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * m.tw + m.phase));
        const a = moteAlpha * tw * 0.88;
        if (m.star && tw > 0.58) {
          const s = m.r * 3.7;
          ctx.strokeStyle = `rgba(${m.hue},${a.toFixed(3)})`;
          ctx.lineWidth = 1.0;
          ctx.beginPath();
          ctx.moveTo(x - s, y); ctx.lineTo(x + s, y);
          ctx.moveTo(x, y - s); ctx.lineTo(x, y + s);
          ctx.stroke();
        }
        ctx.fillStyle = `rgba(${m.hue},${a.toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(x, y, m.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    // 2. Beat 3 (3.80..5.70s): Astral energy surge from chest star (0.658, 0.534) -> floating Gemini star (0.496, 0.328)
    if (t >= 3.80 && t <= 5.70) {
      const fp = clamp((t - 3.80) / 1.90);
      const fg = Math.sin(fp * Math.PI);
      const [sx, sy] = this.imgToScreen(0.658 - fp * 0.162, 0.534 - fp * 0.206, px, py);
      this.drawStarFlare(sx, sy, Math.min(this.w, this.h) * 0.22, fg * 0.92, fg * 0.30);
    }

    // 3. Beat 4 (6.30..7.50s): Eyes-open twin sapphire glint at chest emblem & floating star
    if (t >= 6.30 && t <= 7.50) {
      const eg = Math.sin(clamp((t - 6.30) / 1.20) * Math.PI);
      const [bx, by] = this.imgToScreen(0.496, 0.328, px, py);
      const [cx, cy] = this.imgToScreen(0.658, 0.534, px, py);
      this.drawStarFlare(bx, by, Math.min(this.w, this.h) * 0.21, eg * 0.86, eg * 0.24);
      this.drawStarFlare(cx, cy, Math.min(this.w, this.h) * 0.14, eg * 0.65, 0);
    }

    // 4. Beat 5 (8.22..10.40s): Gemini 4-point starburst eruption + orbital rings + wide anamorphic beam!
    if (t >= 8.22 && t <= 10.40) {
      const bp = clamp((t - 8.22) / 2.18);
      const burst = smooth(0.0, 0.20, bp) * Math.pow(1 - smooth(0.18, 1.0, bp), 1.18);
      const [bx, by] = this.imgToScreen(0.496, 0.328, px, py);
      const [cx, cy] = this.imgToScreen(0.658, 0.534, px, py);
      const baseR = Math.min(this.w, this.h);
      this.drawStarFlare(bx, by, baseR * 0.58, burst * 1.20, burst * 0.96, bp * 0.09);
      this.drawStarFlare(cx, cy, baseR * 0.26, burst * 0.88, 0);
      this.drawOrbitalRing(bx, by, baseR * (0.14 + bp * 0.28), baseR * (0.045 + bp * 0.09), -0.35 + bp * 0.6, burst * 0.65);
      this.drawOrbitalRing(bx, by, baseR * (0.12 + bp * 0.22), baseR * (0.04 + bp * 0.08), 0.55 - bp * 0.5, burst * 0.52);
    }

    // 5. Beat 6 Ending Dispersion
    this.drawOutroDispersion(t, px, py);

    // 6. Living Gemini cosmos pulse
    const loopIn = smooth(9.2, 10.5, t);
    if (loopIn > 0.01 && flareKeep > 0.01) {
      const pulse = 0.55 + 0.45 * Math.sin(t * 1.57);
      const [bx, by] = this.imgToScreen(0.496, 0.328, px, py);
      const [cx, cy] = this.imgToScreen(0.658, 0.534, px, py);
      this.drawStarFlare(
        bx, by, Math.min(this.w, this.h) * 0.36,
        loopIn * (0.28 + 0.16 * pulse) * flareKeep,
        loopIn * 0.11 * pulse * flareKeep,
        Math.sin(t * 0.4) * 0.03
      );
      this.drawStarFlare(
        cx, cy, Math.min(this.w, this.h) * 0.15,
        loopIn * (0.20 + 0.14 * Math.sin(t * 2.1 + 1.1)) * flareKeep,
        0
      );
    }
  }
}
