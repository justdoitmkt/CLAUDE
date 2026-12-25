'use strict';
/* ───────── Red: conecta teléfonos entre sí ─────────
   La sala (un WebSocket en /sala/CÓDIGO) solo sirve para encontrarse. En cuanto se puede, cada par de teléfonos abre un canal
   directo (WebRTC): en la misma red Wi‑Fi los datos no salen del módem. Si el módem no deja, los mensajes pasan por la sala, más espaciados.
   Dos clases de envío:  di() llega siempre, una vez y en orden, aunque se cambie de camino;  ya() es una foto que puede perderse. */
const Red = {
  ws: null, cod: '', yo: -1, j: new Map(), abre_: 0, cierra_: 0, oye: null, evento: null, tP: 0, int: 0, soloSala: false,
  ABC: 'ABCDEFGHJKMNPQRSTUVWXYZ23456789',
  azar(n) { const b = crypto.getRandomValues(new Uint8Array(n * 2)); let s = ''; for (const v of b) if (s.length < n && v < 248) s += this.ABC[v % 31]; return s.length < n ? this.azar(n) : s; },
  // ¿Esta página puede abrir salas? El juego dentro de otra página o sin servidor, no
  puede() { return !window.EMBED && window.self === window.top && /^https?:$/.test(location.protocol) && !!window.WebSocket; },
  url(cod, n, t) { const u = new URL('sala/' + cod, location.href); u.protocol = u.protocol === 'https:' ? 'wss:' : 'ws:'; u.search = '?' + new URLSearchParams({ n, t, i: this.yo, d: this.ap || '' }); u.hash = ''; return u.href; },
  entra(cod, n, t, ap) { this.sale(); this.ap = ap; this.cod = cod; this.n = n; this.t = t; this.int = 0; this.vivo = true; return this.conecta(); },
  conecta() {
    return new Promise((ok, mal) => {
      let hecho = false; const w = this.ws = new WebSocket(this.url(this.cod, this.n, this.t)), fin = e => { if (!hecho) { hecho = true; mal(e); } }; const tt = setTimeout(() => { fin(new Error('tiempo')); try { w.close(); } catch (e) { } }, 12000);
      w.onmessage = m => {
        const d = m.data; if (typeof d !== 'string' || d === 'q' || this.ws !== w) return; if (d[0] !== '{') { const i = +d[0]; if (this.j.has(i)) this.llega(i, d.slice(1), 0); return; }
        const o = JSON.parse(d); if (o.k === 'hola') { clearTimeout(tt); if (this.u && this.u !== o.u) for (const i of [...this.j.keys()]) this.baja(i); this.u = o.u; this.yo = o.i; this.int = 0; const si = new Set(o.l.map(q => q.i)); for (const j of [...this.j.values()]) if (!si.has(j.i) && !j.dir) this.baja(j.i); for (const q of o.l) this.alta(q.i, q.n, q.u); if (!hecho) { hecho = true; ok(o); } this.di_('red'); }
        else if (o.k === 'entra') { this.alta(o.i, o.n, o.u); } else if (o.k === 'sale') { const j = this.j.get(o.i); if (j && j.dir) j.huerf = 1; else this.baja(o.i); }
      };
      w.onclose = e => { clearTimeout(tt); if (this.ws !== w) return; this.ws = null; if (!hecho) { const x = new Error('cierre'); x.c = e.code; fin(x); } if (!this.vivo) return; if (e.code >= 4000) { this.di_('fuera', e.code); return; } this.di_('red'); this.int++; setTimeout(() => { if (this.vivo && !this.ws) this.conecta().catch(() => { }); }, Math.min(12000, 600 * 1.7 ** this.int)); };
      w.onerror = () => { };
    });
  },
  di_(k, v) { if (this.evento) this.evento(k, v); },
  sala() { return !!this.ws && this.ws.readyState === 1; },
  sale() { this.vivo = false; for (const i of [...this.j.keys()]) this.baja(i, 1); const w = this.ws; this.ws = null; if (w) try { w.close(1000); } catch (e) { } this.yo = -1; this.u = ''; },
  // ── Cada compañero ──
  alta(i, n, u) {
    let j = this.j.get(i); if (j && j.u !== u) { this.baja(i); j = null; } // otra persona, o la misma que volvió a abrir el juego
    if (!j) { j = { i, n, u, ns: 1, sal: new Map(), nr: 1, esp: new Map(), dir: false, pc: null, ep: 0, col: [], te: 0, vi: performance.now(), rtt: 0, ta: 0 }; this.j.set(i, j); this.di_('entra', j); } else { j.n = n; j.huerf = 0; }
    if (!this.soloSala && window.RTCPeerConnection && this.yo < i && !j.dir) this.ofrece(j); return j;
  },
  baja(i, cal) { const j = this.j.get(i); if (!j) return; this.j.delete(i); this.suelta(j); clearTimeout(j.tr); if (!cal) this.di_('sale', j); },
  suelta(j) { j.dir = false; const p = j.pc; j.pc = null; if (p) { p.onicecandidate = p.onconnectionstatechange = null; for (const c of [j.cr, j.cu]) if (c) c.onopen = c.onclose = c.onmessage = null; try { p.close(); } catch (e) { } } j.cr = j.cu = null; j.col = []; j.rem = false; },
  // ── Canal directo. Ofrece siempre el de número menor ──
  crea(j, ep) {
    this.suelta(j); j.ep = ep; const p = j.pc = new RTCPeerConnection({ iceServers: [{ urls: ['stun:stun.cloudflare.com:3478', 'stun:stun.l.google.com:19302'] }] });
    j.cr = p.createDataChannel('r', { negotiated: true, id: 0 }); j.cu = p.createDataChannel('u', { negotiated: true, id: 1, ordered: false, maxRetransmits: 0 });
    const ab = () => { if (j.pc === p && j.cr.readyState === 'open' && j.cu.readyState === 'open' && !j.dir) { j.dir = true; j.te = 0; clearTimeout(j.tr); this.repite(j); this.di_('red'); } }; j.cr.onopen = j.cu.onopen = ab; j.cr.onmessage = j.cu.onmessage = e => this.llega(j.i, e.data, 1); j.cr.onclose = () => this.cae(j, p);
    p.onicecandidate = e => { if (e.candidate) this.senal(j, { e: ep, c: e.candidate.toJSON() }); }; p.onconnectionstatechange = () => { const s = p.connectionState; if (s === 'failed' || s === 'closed') this.cae(j, p); else if (s === 'disconnected') setTimeout(() => { if (j.pc === p && p.connectionState === 'disconnected') this.cae(j, p); }, 3500); };
    clearTimeout(j.tr); j.tr = setTimeout(() => { if (j.pc === p && !j.dir) this.cae(j, p); }, 14000); return p;
  },
  cae(j, p) { if (j.pc !== p || !this.j.has(j.i)) return; const era = j.dir; this.suelta(j); clearTimeout(j.tr); if (era) { if (j.huerf) { this.baja(j.i); return; } this.repite(j); this.di_('red'); } if (this.yo < j.i && j.te < 6) j.tr = setTimeout(() => { if (this.j.get(j.i) === j && !j.dir) this.ofrece(j); }, [500, 4000, 12000, 25000, 60000, 120000][j.te++]); },
  senal(j, s) { if (this.sala()) this.ws.send(j.i + JSON.stringify({ k: 's', s })); },
  async ofrece(j) { if (!this.sala()) return; const ep = Date.now() % 1e9, p = this.crea(j, ep); try { await p.setLocalDescription(await p.createOffer()); this.senal(j, { e: ep, o: p.localDescription.sdp }); } catch (e) { this.cae(j, p); } },
  async atiende(j, s) {
    if (this.soloSala || !window.RTCPeerConnection) return; let p = j.pc;
    try {
      if (s.o) { p = this.crea(j, s.e); await p.setRemoteDescription({ type: 'offer', sdp: s.o }); j.rem = true; await p.setLocalDescription(await p.createAnswer()); this.senal(j, { e: s.e, a: p.localDescription.sdp }); }
      else if (!p || s.e !== j.ep) return; else if (s.a) { await p.setRemoteDescription({ type: 'answer', sdp: s.a }); j.rem = true; } else if (s.c) { if (j.rem) await p.addIceCandidate(s.c); else j.col.push(s.c); return; }
      if (j.pc === p) for (const c of j.col.splice(0)) await p.addIceCandidate(c).catch(() => { });
    } catch (e) { if (s.o || s.a) this.cae(j, p); }
  },
  // ── Envíos ──
  crudo(j, t, r) { if (j.dir) { const c = r ? j.cr : j.cu; if (c && c.readyState === 'open') { if (!r && c.bufferedAmount > 48000) return; try { c.send(t); return; } catch (e) { } } } if (this.sala()) { if (!r && this.ws.bufferedAmount > 24000) return; this.ws.send(j.i + t); } },
  di(m, i) { if (i === undefined) { for (const j of this.j.values()) this.di(m, j.i); return; } const j = this.j.get(i); if (!j) return; const t = JSON.stringify(m), n = j.ns++; j.sal.set(n, { t, h: performance.now() }); this.crudo(j, n + '#' + t, 1); },
  ya(m, i) { const j = this.j.get(i); if (!j) return; m.ak = j.nr - 1; this.crudo(j, JSON.stringify(m), 0); },
  // Lo que falta por confirmar se manda otra vez por el camino que haya
  repite(j, vi = 0) { const t = performance.now(); for (const [n, q] of j.sal) if (t - q.h >= vi) { q.h = t; this.crudo(j, n + '#' + q.t, 1); } },
  acusa(j, a) { for (const n of j.sal.keys()) { if (n > a) break; j.sal.delete(n); } },
  llega(i, t, dir) {
    const j = this.j.get(i); if (!j) return; j.vi = performance.now(); const c = t.indexOf('#');
    if (c > 0 && c < 12 && t[0] !== '{') { const n = +t.slice(0, c); if (n < j.nr) return; j.esp.set(n, t.slice(c + 1)); while (j.esp.has(j.nr)) { const x = j.esp.get(j.nr); j.esp.delete(j.nr); j.nr++; let m; try { m = JSON.parse(x); } catch (e) { continue; } this.entrega(j, m); if (this.j.get(i) !== j) return; } return; }
    let m; try { m = JSON.parse(t); } catch (e) { return; } if (m.k === 's') { this.atiende(j, m.s); return; } if (m.ak !== undefined) this.acusa(j, m.ak); this.entrega(j, m);
  },
  entrega(j, m) { if (m.k === 'eco') return; try { if (this.oye) this.oye(j, m); } catch (e) { if (!this.nEr || this.nEr < 12) { this.nEr = (this.nEr || 0) + 1; console.error('red ' + m.k + ': ' + (e.stack || e)); } } },
  // Pulso de mantenimiento: acuses, repeticiones y vida de la sala
  paso() { const t = performance.now(); if (t - this.tP < 400) return; this.tP = t; for (const j of this.j.values()) { this.ya({ k: 'eco' }, j.i); if (j.sal.size) this.repite(j, j.dir ? 1500 : 2500); } if (this.sala() && t - (this.tV || 0) > 20000) { this.tV = t; this.ws.send('p'); } }
};
