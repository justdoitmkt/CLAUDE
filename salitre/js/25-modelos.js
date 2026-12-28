'use strict';
// ───────── Carga del paquete de modelos (datos/modelos.bin) ─────────
// Brillo, dureza y relieve por modelo
const BRILLOS = { vocho: [.75, 46, .5], sedan: [.5, 30, .8], camioneta: [.5, 30, .8], bomba: [.45, 28, .8], saguaro: [.08, 10, 1.5], coyote: [.05, 10, 1], alacran: [.5, 34, 1.2], soldado: [.2, 20, 1] };
const Modelos = {
  t: {},
  async cargar() {
    const buf = await recurso('modelos.bin'), n = new DataView(buf).getUint32(0, true), idx = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), B = 4 + n;
    await Promise.all(Object.entries(idx).map(async ([k, e]) => {
      const v = (C, r) => new C(buf.slice(B + r[0], B + r[0] + r[1])), g = new THREE.BufferGeometry(), q = v(Int16Array, e.p), P = new Float32Array(e.n * 3);
      for (let i = 0; i < e.n; i++) for (let j = 0; j < 3; j++) P[i * 3 + j] = q[i * 4 + j] / 32767 * e.es[j];
      g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(v(Int8Array, e.nr), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(v(Float32Array, e.uv), 2)); g.setIndex(new THREE.BufferAttribute(v(e.n > 65535 ? Uint32Array : Uint16Array, e.i), 1));
      if (e.j) { g.setAttribute('skinIndex', new THREE.BufferAttribute(v(Uint8Array, e.j), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(v(Uint8Array, e.w), 4, true)); }
      const im = await aImagen(buf.slice(B + e.t[0], B + e.t[0] + e.t[1]), 'image/jpeg'), t = new THREE.Texture(G.rap ? Rap.chica(im) : im); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = G.rap ? 1 : 8; t.needsUpdate = true;
      this.t[k] = { g, tex: t, h: e.h, mn: e.mn, mx: e.mx, mat: lucir(new THREE.MeshLambertMaterial({ map: t }), ...(BRILLOS[k] || [.12, 14, 1])) };
    })); await Armeria.cargar();
  }
};
