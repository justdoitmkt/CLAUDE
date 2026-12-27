// Sala de SALITRE: presenta entre sí a los teléfonos de una partida y, si no logran hablarse directo, les pasa los mensajes.
// No guarda partidas ni datos de nadie: solo quién está conectado y, por unos segundos, quién se acaba de caer.
import { DurableObject } from "cloudflare:workers";

const TOPE = 6; // jugadores por sala
const GRACIA = 20_000; // ms para volver sin que los demás te den por ido
const LARGO = 48_000; // caracteres por mensaje
const RITMO = 400; // mensajes por segundo y persona

type Quien = { i: number; n: string; t: string; u: string; d: string };
type Ido = Quien & { h: number };

const limpia = (s: string | null) => (s ?? "").replace(/[^\p{L}\p{N} ._-]/gu, "").trim().slice(0, 14) || "Alguien";
const ficha = () => Array.from(crypto.getRandomValues(new Uint8Array(6)), (b) => b.toString(16).padStart(2, "0")).join("");

export class Rooms extends DurableObject {
  cuenta = new WeakMap<WebSocket, { s: number; n: number }>();

  constructor(ctx: any, env: any) {
    super(ctx, env);
    ctx.setWebSocketAutoResponse(new (globalThis as any).WebSocketRequestResponsePair("p", "q"));
  }

  quienes(menos?: WebSocket): [WebSocket, Quien][] {
    return (this as any).ctx.getWebSockets().filter((w: WebSocket) => w !== menos && w.readyState === 1).map((w: any) => [w, w.deserializeAttachment()]).filter((q: any) => q[1]);
  }

  async idos(): Promise<Ido[]> {
    return (await (this as any).ctx.storage.get("idos")) ?? [];
  }

  async fetch(request: Request): Promise<Response> {
    const u = new URL(request.url), t = u.searchParams.get("t") ?? "", d = (u.searchParams.get("d") ?? "").slice(0, 40), pide = Number(u.searchParams.get("i") ?? -1);
    const par = new (globalThis as any).WebSocketPair(), [suyo, mio] = [par[0], par[1]] as [WebSocket, any];
    const fuera = (c: number, r: string) => { mio.accept(); mio.close(c, r); return new Response(null, { status: 101, webSocket: suyo } as any); };
    if (!/^[\w-]{16,64}$/.test(t)) return fuera(4001, "ficha");
    let idos = await this.idos(), yo: Quien | null = null;
    for (const [w, q] of this.quienes()) if (q.t === t) { yo = q; try { (w as any).serializeAttachment(null); w.close(4005, "otra conexion"); } catch { /* ya estaba cerrada */ } }
    const f = idos.find((q) => q.t === t);
    if (f) { idos = idos.filter((q) => q !== f); yo ??= { i: f.i, n: f.n, t, u: f.u, d }; }
    // El mismo aparato volvió a abrir el juego: su lugar anterior se libera de inmediato
    if (d) {
      for (const [w, q] of this.quienes()) if (q.d === d && q.t !== t) { try { (w as any).serializeAttachment(null); w.close(4005, "otra conexion"); } catch { /* ya estaba cerrada */ } this.avisa({ k: "sale", i: q.i }); }
      for (const q of idos) if (q.d === d) this.avisa({ k: "sale", i: q.i });
      idos = idos.filter((q) => q.d !== d);
    }
    const otros = this.quienes();
    if (!yo) {
      let usados = new Set([...otros.map((q) => q[1].i), ...idos.map((q) => q.i)]);
      if (otros.length >= TOPE) return fuera(4002, "llena");
      if (usados.size >= TOPE) { const v = idos.shift()!; this.avisa({ k: "sale", i: v.i }); usados = new Set([...usados].filter((i) => i !== v.i)); }
      let i = pide >= 0 && pide < TOPE && Number.isInteger(pide) && !usados.has(pide) ? pide : 0;
      while (usados.has(i)) i++;
      yo = { i, n: "", t, u: ficha(), d };
    }
    yo.n = limpia(u.searchParams.get("n"));
    await (this as any).ctx.storage.put("idos", idos);
    (this as any).ctx.acceptWebSocket(mio);
    mio.serializeAttachment(yo);
    mio.send(JSON.stringify({ k: "hola", i: yo.i, u: yo.u, l: [...otros.map(([, q]) => ({ i: q.i, n: q.n, u: q.u })), ...idos.map((q) => ({ i: q.i, n: q.n, u: q.u }))] }));
    this.avisa({ k: "entra", i: yo.i, n: yo.n, u: yo.u }, mio);
    return new Response(null, { status: 101, webSocket: suyo } as any);
  }

  avisa(o: unknown, menos?: WebSocket) {
    const s = JSON.stringify(o);
    for (const [w] of this.quienes(menos)) try { w.send(s); } catch { /* se está yendo */ }
  }

  webSocketMessage(ws: any, m: string | ArrayBuffer) {
    const q = ws.deserializeAttachment() as Quien | null;
    if (!q || typeof m !== "string" || m.length > LARGO) return;
    const s = Math.floor(Date.now() / 1000), c = this.cuenta.get(ws) ?? { s, n: 0 };
    if (c.s !== s) { c.s = s; c.n = 0; }
    this.cuenta.set(ws, c);
    if (++c.n > RITMO) return;
    const a = m.charCodeAt(0) - 48;
    if (a < 0 || a >= TOPE || a === q.i) return;
    for (const [w, o] of this.quienes(ws)) if (o.i === a) { try { w.send(q.i + m.slice(1)); } catch { /* se está yendo */ } return; }
  }

  async webSocketClose(ws: any, code: number) {
    const q = ws.deserializeAttachment() as Quien | null;
    try { ws.close(code === 1005 || code === 1006 ? 1000 : code); } catch { /* ya cerrada */ }
    if (!q) return;
    ws.serializeAttachment(null);
    if (code === 1000) { this.avisa({ k: "sale", i: q.i }, ws); return; }
    const idos = (await this.idos()).filter((o) => o.t !== q.t);
    idos.push({ ...q, h: Date.now() + GRACIA });
    await (this as any).ctx.storage.put("idos", idos);
    await (this as any).ctx.storage.setAlarm(idos[0].h);
  }

  async webSocketError(ws: any) { await this.webSocketClose(ws, 1006); }

  async alarm() {
    const t = Date.now(), idos = await this.idos(), quedan = idos.filter((q) => q.h > t);
    for (const q of idos) if (q.h <= t) this.avisa({ k: "sale", i: q.i });
    if (quedan.length) { await (this as any).ctx.storage.put("idos", quedan); await (this as any).ctx.storage.setAlarm(quedan[0].h); } else await (this as any).ctx.storage.deleteAll();
  }
}

// /sala/CÓDIGO → su sala. Devuelve null si la petición no es para una sala.
export function sala(request: Request, env: any): Promise<Response> | Response | null {
  const u = new URL(request.url), m = /^\/sala\/([A-HJKMNP-Z2-9]{5})$/.exec(u.pathname);
  if (!u.pathname.startsWith("/sala/")) return null;
  if (!m || request.headers.get("upgrade")?.toLowerCase() !== "websocket") return new Response("Aquí solo entran partidas de SALITRE.", { status: 404 });
  const o = request.headers.get("origin");
  if (o && new URL(o).host !== u.host) return new Response("Origen no permitido", { status: 403 });
  // Modo en equipo apagado: se enciende con "durableObject": "Rooms" en app.manifest.json
  if (!env?.ROOMS) return new Response("El modo en equipo está apagado por ahora.", { status: 503 });
  return env.ROOMS.get(env.ROOMS.idFromName(m[1])).fetch(request);
}
