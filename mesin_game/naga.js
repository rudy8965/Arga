// Naga untuk video Arga (file baru 31 Des 2026, cerita "Kesatria Naga Terkecil").
// buatNaga(induk, {skala, sisik, gelap, perut, membran, mata, tanduk, seed}) -> N
//   N.g (grup akar, hadap -Y seperti tokoh), N.pelana (tempat penunggang), N.dada (batu/rantai), N.mulut (asal api), N.kepala
//   N.atur(f, {kepak, lipat, buka, toleh, angguk, ekor, terbang, kaki}) dipanggil tiap frame.
// semburApi(induk, {warna, inti, hitam, n, panjang, lebar}) -> {g, atur(f, kuat)}  : api partikel dari mulut (arah -Y lokal)
import { THREE, R, lin, polos, kotak, bola, kerucut, grup, acak, kanvasTex } from '/mesin_game/mesin.js';

export function sisikTex(dasar, gelap, seed = 1) {
  const r = acak(seed);
  return kanvasTex(512, 512, (g, w, h) => {
    g.fillStyle = gelap; g.fillRect(0, 0, w, h);
    const s = 32;
    for (let y = -1; y < h / (s * 0.6) + 1; y++) for (let x = -1; x < w / s + 1; x++) {
      const cx = x * s + (y % 2 ? s / 2 : 0), cy = y * s * 0.6, k = r(-18, 18);
      const gr = g.createRadialGradient(cx, cy - s * 0.2, 2, cx, cy, s * 0.62);
      gr.addColorStop(0, `rgb(${dasar[0] + 30 + k},${dasar[1] + 30 + k},${dasar[2] + 30 + k})`);
      gr.addColorStop(0.7, `rgb(${dasar[0] + k},${dasar[1] + k},${dasar[2] + k})`);
      gr.addColorStop(1, gelap);
      g.fillStyle = gr; g.beginPath(); g.ellipse(cx, cy, s * 0.55, s * 0.5, 0, 0, Math.PI); g.lineTo(cx - s * 0.55, cy); g.fill();
    }
  }, [3, 3]);
}
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _u = new THREE.Vector3(0, 1, 0), _q = new THREE.Quaternion();
const CYL = new THREE.CylinderGeometry(1, 1, 1, 10, 1);
function tulang(induk, a, b, r0, m) {   // silinder dari titik a ke b (koordinat lokal induk)
  const o = new THREE.Mesh(CYL, m); o.castShadow = true; induk.add(o); aturTulang(o, a, b, r0); return o;
}
function aturTulang(o, a, b, r0) {
  _a.set(...a); _b.set(...b); const d = _b.clone().sub(_a), L = d.length();
  o.position.copy(_a).addScaledVector(d, 0.5); o.quaternion.copy(_q.setFromUnitVectors(_u, d.normalize())); o.scale.set(r0, L, r0);
}
function membranGeo(titik) {   // kipas dari titik[0] ke tepi titik[1..]
  const g = new THREE.BufferGeometry(), pos = [];
  for (let i = 1; i < titik.length - 1; i++) pos.push(...titik[0], ...titik[i], ...titik[i + 1]);
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); return g;
}
const bez = (p0, p1, p2, t) => p0.map((v, i) => (1 - t) * (1 - t) * v + 2 * (1 - t) * t * p1[i] + t * t * p2[i]);

export function buatNaga(induk, { skala = 1, sisik = [150, 40, 30], gelap = '#3a0d08', perut = [0.85, 0.62, 0.35], membran = [0.55, 0.12, 0.08],
  mata = [1, 0.75, 0.1], tanduk = [0.85, 0.8, 0.7], seed = 1, duri = null } = {}) {
  const r = acak(seed), N = { g: grup([0, 0, 0], induk), kaki: [], sayap: [] };
  N.g.scale.setScalar(skala); N.skala = skala;
  const tex = sisikTex(sisik, gelap, seed), SM = new THREE.MeshStandardMaterial({ map: tex, color: 0xffffff, roughness: 0.5, metalness: 0.15 });
  const PM = polos(perut, 0.6), TM = polos(tanduk, 0.45), DM = polos(duri || tanduk.map(v => v * 0.8), 0.5);
  const MM = new THREE.MeshStandardMaterial({ color: lin(...membran), roughness: 0.75, side: THREE.DoubleSide, transparent: true, opacity: 0.94, emissive: lin(...membran), emissiveIntensity: 0.08 });
  N.mataM = new THREE.MeshStandardMaterial({ color: lin(...mata), emissive: lin(...mata), emissiveIntensity: 2.2, roughness: 0.2 });
  const badan = N.badan = grup([0, 0, 1.75], N.g);
  bola([0.8, 1.2, 0.5], [0, -0.1, -0.5], PM, badan);   // perut
  N.pelana = grup([0, -0.55, 0.92], badan);
  N.dada = grup([0, -1.8, -0.32], badan, [R(-35), 0, 0]);
  // tubuh mulus: tabung sepanjang tulang punggung (ekor - badan - leher), dibentuk ulang tiap frame
  const NS = 120, NK = 18, geo = new THREE.BufferGeometry(), pos = new Float32Array((NS + 1) * (NK + 1) * 3), uv = new Float32Array((NS + 1) * (NK + 1) * 2), col = new Float32Array((NS + 1) * (NK + 1) * 3), idx = [];
  for (let i = 0; i <= NS; i++) for (let k = 0; k <= NK; k++) {
    const q = i * (NK + 1) + k; uv[q * 2] = k / NK; uv[q * 2 + 1] = i / NS * 9;
    if (i < NS && k < NK) { const a = q, b2 = q + NK + 1; idx.push(a, b2, a + 1, b2, b2 + 1, a + 1); }
  }
  geo.setIndex(idx); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const TM2 = new THREE.MeshStandardMaterial({ map: tex, vertexColors: true, roughness: 0.5, metalness: 0.15 });
  const tubuh = new THREE.Mesh(geo, TM2); tubuh.castShadow = true; tubuh.receiveShadow = true; tubuh.frustumCulled = false; N.g.add(tubuh);
  const DURI = [];
  for (let i = 0; i < 26; i++) DURI.push(kerucut(1, 0, 1, [0, 0, 0], DM, N.g));
  const _T = new THREE.Vector3(), _N = new THREE.Vector3(), _B = new THREE.Vector3(), _P = new THREE.Vector3(), UP = new THREE.Vector3(0, 0, 1), _qq = new THREE.Quaternion(), _z = new THREE.Vector3(0, 1, 0);
  const tP = lin(...perut), tS = lin(sisik[0] / 255, sisik[1] / 255, sisik[2] / 255), kP = [tP.r / Math.max(0.02, tS.r), tP.g / Math.max(0.02, tS.g), tP.b / Math.max(0.02, tS.b)].map(v => Math.min(4, v));
  N.bentuk = (titik, jari) => {   // titik: [[x,y,z]...] ekor->kepala, jari: jari-jari tiap titik
    const kurva = new THREE.CatmullRomCurve3(titik.map(p => new THREE.Vector3(...p)), false, 'centripetal');
    const n = titik.length - 1; let d = 0;
    for (let i = 0; i <= NS; i++) {
      const t = i / NS; kurva.getPoint(t, _P); kurva.getTangent(t, _T);
      const fi = t * n, i0 = Math.min(n - 1, Math.floor(fi)), rr = jari[i0] + (jari[i0 + 1] - jari[i0]) * (fi - i0);
      _N.copy(UP).addScaledVector(_T, -UP.dot(_T)).normalize(); _B.crossVectors(_T, _N).normalize();
      for (let k = 0; k <= NK; k++) {
        const th = k / NK * Math.PI * 2, cx = Math.cos(th), sz = Math.sin(th), q = (i * (NK + 1) + k) * 3;
        const lebar = rr * 1.08, tinggi = rr * (sz < 0 ? 0.92 : 1);
        pos[q] = _P.x + _B.x * cx * lebar + _N.x * sz * tinggi; pos[q + 1] = _P.y + _B.y * cx * lebar + _N.y * sz * tinggi; pos[q + 2] = _P.z + _B.z * cx * lebar + _N.z * sz * tinggi;
        const pp = Math.max(0, Math.min(1, (-sz - 0.3) * 2.2));
        col[q] = 1 + (kP[0] - 1) * pp; col[q + 1] = 1 + (kP[1] - 1) * pp; col[q + 2] = 1 + (kP[2] - 1) * pp;
      }
      if (i % 4 === 2 && d < 26 && t > 0.08 && t < 0.97) {
        const c = DURI[d++]; c.position.copy(_P).addScaledVector(_N, rr * 0.9); const tD = Math.max(0.1, rr * 0.5); c.scale.set(rr * 0.2 + 0.03, tD, rr * 0.2 + 0.03);
        c.quaternion.copy(_qq.setFromUnitVectors(_z, _N)); c.translateY(tD * 0.35);
      }
    }
    for (; d < 26; d++) DURI[d].visible = false;
    geo.attributes.position.needsUpdate = true; geo.attributes.color.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
  };
  // kepala
  const kp = N.kepala = grup([0, 0, 0], N.g);
  bola([0.5, 0.62, 0.44], [0, 0.05, 0.05], SM, kp);
  kotak([0.6, 0.95, 0.36], [0, -0.65, 0.04], SM, 0.14, kp);
  kotak([0.66, 0.4, 0.14], [0, -0.3, 0.3], SM, 0.06, kp);   // alis
  for (const sx of [-1, 1]) {
    bola([0.1, 0.13, 0.08], [sx * 0.26, -0.28, 0.2], N.mataM, kp);
    const t1 = grup([sx * 0.2, 0.25, 0.32], kp, [R(-60), 0, sx * R(18)]); kerucut(0.11, 0.02, 0.9, [0, 0, 0.45], TM, t1);
    const t2 = grup([sx * 0.35, 0.1, 0.1], kp, [R(-75), 0, sx * R(50)]); kerucut(0.06, 0.01, 0.45, [0, 0, 0.22], TM, t2);
    bola([0.04, 0.04, 0.03], [sx * 0.12, -1.1, 0.16], polos([0.1, 0.05, 0.04], 0.6), kp);
  }
  const rah = N.rahang = grup([0, -0.1, -0.12], kp);
  kotak([0.52, 0.95, 0.16], [0, -0.52, -0.04], SM, 0.07, rah);
  const GIGI = polos([0.95, 0.92, 0.85], 0.4);
  for (let i = 0; i < 5; i++) for (const sx of [-1, 1]) { const o = kerucut(0.035, 0, 0.12, [sx * 0.22, -0.9 + i * 0.13, 0.08], GIGI, rah); const o2 = kerucut(0.035, 0, 0.12, [sx * 0.24, -1.0 + i * 0.13, -0.14], GIGI, kp); o2.rotation.x = Math.PI; }
  N.mulut = grup([0, -1.25, -0.08], kp);
  N.ujungEkor = grup([0, 0, 0], N.g); { const sp = kerucut(0.3, 0, 0.7, [0, 0, 0], DM, N.ujungEkor); sp.rotation.x = -Math.PI / 2; }
  // kaki: depan dan belakang
  for (const [y, z, dep] of [[-1.05, 1.45, 1], [1.15, 1.45, 0]]) for (const sx of [-1, 1]) {
    const pa = grup([sx * 0.72, y, z], N.g);
    bola([0.45, 0.55, 0.6], [0, 0, -0.15], SM, pa);
    const lu = grup([0, 0, -0.55], pa); tulang(lu, [0, 0, 0], [0, dep ? -0.15 : 0.25, -0.55], 0.24, SM);
    const kk = grup([0, dep ? -0.15 : 0.25, -0.55], lu); bola([0.3, 0.4, 0.14], [0, -0.12, -0.3], SM, kk);
    for (let j = -1; j <= 1; j++) { const c = kerucut(0.05, 0, 0.22, [j * 0.12, -0.42, -0.34], TM, kk); c.rotation.x = R(-100); }
    N.kaki.push({ pa, lu, kk, dep, sx });
  }
  // sayap: tulang lengan + jari + membran
  for (const sx of [-1, 1]) {
    const sb = grup([sx * 0.7, -0.75, 2.45], N.g), P = {
      bahu: [0, 0, 0], siku: [sx * 2.0, 0.35, 0.55], pg: [sx * 3.5, 0.7, 0.25],
      j1: [sx * 5.4, -0.3, -0.2], j2: [sx * 5.0, 1.7, -0.7], j3: [sx * 3.8, 2.7, -1.0], j4: [sx * 2.3, 3.0, -1.0], ujung: [sx * 0.25, 2.4, -0.55] };
    tulang(sb, P.bahu, P.siku, 0.12, SM); tulang(sb, P.siku, P.pg, 0.09, SM);
    for (const j of ['j1', 'j2', 'j3', 'j4']) tulang(sb, P.pg, P[j], 0.045, SM);
    const c = kerucut(0.08, 0, 0.35, P.pg, TM, sb); c.rotation.z = sx * R(-60);
    const tepi = [P.j1, [sx * 4.8, 0.6, -0.25], P.j2, [sx * 4.0, 2.0, -0.75], P.j3, [sx * 2.9, 2.5, -0.9], P.j4, [sx * 1.4, 2.4, -0.7], P.ujung, P.bahu, P.siku];
    const mem = new THREE.Mesh(membranGeo([P.pg, ...tepi]), MM); mem.castShadow = true; sb.add(mem);
    N.sayap.push({ sb, sx });
  }
  N.fase = r(0, 6);
  N.atur = (f, o = {}) => {
    const det = f / 30 + N.fase, kepak = o.kepak ?? 0, lipat = o.lipat ?? 1, terbang = o.terbang ?? 0;
    const naik = terbang ? Math.sin(det * (o.laju ?? 4)) * 0.18 : Math.sin(det * 1.2) * 0.03;
    badan.position.z = 1.75 + naik; badan.rotation.x = R((o.condong ?? 0) + (terbang ? -6 : 0));
    // leher: lengkung dari dada ke kepala
    const toleh = o.toleh ?? Math.sin(det * 0.7) * 10, angguk = o.angguk ?? Math.sin(det * 0.9) * 5;
    const p0 = [0, -1.15, 2.0 + naik], p2 = [Math.sin(R(toleh)) * 2.3, -1.6 - Math.cos(R(toleh)) * 1.9, 3.7 + naik - angguk * 0.04 + (o.tinggiKepala ?? 0)];
    const p1 = [p2[0] * 0.2, -2.6, 2.6 + naik];
    kp.position.set(p2[0], p2[1] - 0.3, p2[2] + 0.1); kp.rotation.set(R(-angguk - 8), R(Math.sin(det * 0.6) * 4), R(toleh), 'ZXY');
    rah.rotation.x = R(-(o.buka ?? (0.06 + Math.max(0, Math.sin(det * 0.5)) * 0.06)) * 40);
    // ekor dan tulang punggung
    const ek = o.ekor ?? 1, T = [], J = [];
    for (let i = 10; i >= 1; i--) { const t = i / 10, x = Math.sin(det * 1.6 - t * 3) * t * 0.9 * ek, z = 1.6 - t * (terbang ? 0.15 : 1.35) + Math.sin(det * 1.3 - t * 2) * t * 0.25 + naik * (1 - t); T.push([x, 1.9 + t * 5.4, Math.max(z, 0.12)]); J.push(0.06 + 0.5 * (1 - t) ** 1.3); }
    T.push([0, 1.25, 1.75 + naik]); J.push(0.82); T.push([0, 0, 1.85 + naik]); J.push(0.98); T.push([0, -1.15, 2.0 + naik]); J.push(0.9);
    for (let i = 1; i <= 6; i++) { const t = i / 6; T.push(bez(p0, p1, p2, t)); J.push(0.62 - t * 0.28); }
    N.bentuk(T, J);
    N.ujungEkor.position.set(T[0][0], T[0][1] + 0.15, T[0][2]);
    // kaki: berdiri atau terlipat saat terbang
    for (const k of N.kaki) {
      const lip = terbang ? (k.dep ? 55 : 70) : 0, jalan = o.jalan ? Math.sin(det * 5 + (k.dep ? 0 : Math.PI) + (k.sx > 0 ? Math.PI : 0)) * 22 : 0;
      k.pa.position.z = 1.45 + naik; k.lu.rotation.x = R(lip + jalan); k.kk.rotation.x = R(-lip * 0.9 - (k.dep ? 0 : 0));
    }
    // sayap: kepak (rotasi pada sumbu badan) dan lipat
    for (const s of N.sayap) {
      const a = terbang ? Math.sin(det * (o.laju ?? 4)) * 38 * kepak + 8 : 0;
      s.sb.position.z = 2.45 + naik;
      s.sb.rotation.set(0, R(s.sx * -a) , R(s.sx * lipat * 62));
      s.sb.scale.set(1 - lipat * 0.5, 1 - lipat * 0.25, 1);
      if (lipat > 0.5) s.sb.rotation.y = R(s.sx * -(20 + lipat * 25));
    }
  };
  N.atur(0);
  return N;
}

// ---------------------------------------------------------------- api partikel
let PUFF = null;
function puff() {
  if (PUFF) return PUFF;
  PUFF = kanvasTex(128, 128, (g, w, h) => { const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.4, 'rgba(255,255,255,0.6)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  return PUFF;
}
export function semburApi(induk, { warna = [1, 0.4, 0.05], inti = [1, 0.9, 0.5], hitam = false, asap = false, n = 70, panjang = 6, lebar = 1.3, seed = 3 } = {}) {
  const r = acak(seed), g = grup([0, 0, 0], induk), P = [];
  for (let i = 0; i < n; i++) {
    const tepi = i % 3 === 0, w = hitam ? (tepi ? [0.5, 0.1, 0.8] : [0.03, 0.01, 0.05]) : asap ? [0.8, 0.8, 0.8] : (tepi ? warna : inti);
    const m = new THREE.SpriteMaterial({ map: puff(), color: lin(...w), transparent: true, depthWrite: false, blending: (hitam && !tepi) || asap ? THREE.NormalBlending : THREE.AdditiveBlending, fog: false });
    const s = new THREE.Sprite(m); g.add(s); P.push({ s, m, off: r(0, 1), dx: r(-1, 1), dz: r(-1, 1), tepi });
  }
  const lampuApi = new THREE.PointLight(lin(...(hitam ? [0.4, 0.1, 0.7] : warna)), 0, 14 * panjang / 6, 1.6); g.add(lampuApi);
  return {
    g, atur(f, kuat = 1) {
      g.visible = kuat > 0.01; lampuApi.intensity = kuat * (hitam ? 8 : asap ? 0 : 30); lampuApi.position.set(0, -panjang * 0.35, 0);
      for (const p of P) {
        const a = ((f / 22) + p.off) % 1, d = a * panjang, sebar = (0.15 + a * lebar) ;
        p.s.position.set(p.dx * sebar * 0.6, -d, p.dz * sebar * 0.5 + (asap ? a * a * 1.2 : 0));
        const uk = (0.25 + a * (asap ? 2.4 : 1.3)) * (p.tepi ? 1.2 : 0.9) * (panjang / 6);
        p.s.scale.set(uk, uk, uk);
        p.m.opacity = kuat * (a < 0.1 ? a / 0.1 : 1 - (a - 0.1) / 0.9) * (hitam && !p.tepi ? 0.95 : asap ? 0.8 : 0.85);
      }
    },
  };
}
