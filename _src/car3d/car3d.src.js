// 3D-кроссовер MOTOR OIL: собирается из простых форм (без модели марки), крутится пальцем/мышью,
// на узлах — точки, по нажатию показывается услуга и цена. Сборка: _src/car3d/build.sh → assets/car3d.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, Shape, ExtrudeGeometry, CylinderGeometry, BoxGeometry, CircleGeometry,
  MeshPhysicalMaterial, MeshStandardMaterial, MeshBasicMaterial, Mesh, Group, DirectionalLight, PMREMGenerator,
  ACESFilmicToneMapping, SRGBColorSpace, CanvasTexture, Vector3, MathUtils, TorusGeometry
} from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

export function mount(root, data, onSelect) {
  const canvas = root.querySelector('canvas');
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = SRGBColorSpace;
  const scene = new Scene();
  const pmrem = new PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  const camera = new PerspectiveCamera(32, 1, 0.1, 100);
  camera.position.set(6.2, 2.4, 6.6);
  const controls = new OrbitControls(camera, canvas);
  controls.target.set(0, 0.75, 0);
  controls.enableZoom = false; controls.enablePan = false; controls.enableDamping = true; controls.dampingFactor = 0.08;
  controls.minPolarAngle = 0.95; controls.maxPolarAngle = 1.5;
  controls.autoRotate = true; controls.autoRotateSpeed = 0.9;
  controls.addEventListener('start', () => { controls.autoRotate = false; });
  root.addEventListener('pointerdown', () => { controls.autoRotate = false; });

  const key = new DirectionalLight(0xfff2dd, 2.2); key.position.set(4, 7, 3); scene.add(key);
  const rim = new DirectionalLight(0xffc20e, 1.6); rim.position.set(-5, 2, -4); scene.add(rim);

  const paint = new MeshPhysicalMaterial({ color: 0x2b2f35, metalness: 0.65, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.08 });
  const glass = new MeshPhysicalMaterial({ color: 0x07090c, metalness: 0.2, roughness: 0.05, clearcoat: 1 });
  const black = new MeshStandardMaterial({ color: 0x0c0c0c, roughness: 0.85 });
  const metal = new MeshStandardMaterial({ color: 0xc9ccd1, metalness: 1, roughness: 0.25 });
  const yellow = new MeshStandardMaterial({ color: 0xffc20e, emissive: 0x3a2a00, metalness: 0.3, roughness: 0.35 });
  const head = new MeshBasicMaterial({ color: 0xfff6e0 });
  const tail = new MeshBasicMaterial({ color: 0xff3b2f });

  const car = new Group(); scene.add(car);
  const W = 1.62;
  const ext = (shape, depth, bevel, mat) => {
    const g = new ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 5, curveSegments: 24 });
    g.translate(0, 0, -depth / 2); const m = new Mesh(g, mat); car.add(m); return m;
  };
  // кузов: боковой профиль с арками колёс
  const b = new Shape();
  b.moveTo(-2.22, 0.34); b.lineTo(-1.92, 0.34); b.absarc(-1.38, 0.42, 0.52, Math.PI + 0.15, -0.15, true);
  b.lineTo(0.86, 0.34); b.absarc(1.4, 0.42, 0.52, Math.PI + 0.15, -0.15, true);
  b.lineTo(2.24, 0.34); b.quadraticCurveTo(2.36, 0.36, 2.34, 0.62); b.quadraticCurveTo(2.32, 0.92, 2.08, 0.98);
  b.lineTo(1.3, 1.1); b.lineTo(-1.86, 1.12); b.quadraticCurveTo(-2.22, 1.1, -2.28, 0.9); b.lineTo(-2.3, 0.5);
  b.quadraticCurveTo(-2.3, 0.34, -2.22, 0.34);
  ext(b, W, 0.09, paint);
  // кабина-стекло и крыша
  const c = new Shape(); c.moveTo(-1.86, 1.08); c.lineTo(-1.62, 1.52); c.lineTo(0.5, 1.55); c.lineTo(1.3, 1.08); c.closePath();
  ext(c, W - 0.2, 0.07, glass);
  const r = new Shape(); r.moveTo(-1.66, 1.5); r.lineTo(0.56, 1.53); r.lineTo(0.46, 1.6); r.lineTo(-1.6, 1.59); r.closePath();
  ext(r, W - 0.16, 0.05, paint);
  // стойки
  [[-0.35, 1.32]].forEach(([x, y]) => { const p = new Mesh(new BoxGeometry(0.09, 0.5, W - 0.02), paint); p.position.set(x, y, 0); p.rotation.z = -0.05; car.add(p); });
  // рейлинги
  [-1, 1].forEach(s => { const rl = new Mesh(new BoxGeometry(1.9, 0.04, 0.05), metal); rl.position.set(-0.55, 1.66, s * 0.62); car.add(rl); });
  // фары, фонари, решётка, полоса бренда
  [-1, 1].forEach(s => {
    const hl = new Mesh(new BoxGeometry(0.06, 0.07, 0.42), head); hl.position.set(2.27, 0.84, s * 0.55); hl.rotation.z = 0.35; car.add(hl);
    const tl = new Mesh(new BoxGeometry(0.06, 0.08, 0.36), tail); tl.position.set(-2.34, 0.92, s * 0.6); car.add(tl);
    const st = new Mesh(new BoxGeometry(3.2, 0.035, 0.02), yellow); st.position.set(0.05, 0.62, s * (W / 2 + 0.1)); car.add(st);
    const sk = new Mesh(new BoxGeometry(2.0, 0.08, 0.04), black); sk.position.set(0.0, 0.38, s * (W / 2 + 0.08)); car.add(sk);
  });
  const gr = new Mesh(new BoxGeometry(0.05, 0.22, 1.0), black); gr.position.set(2.33, 0.6, 0); car.add(gr);
  const tlBar = new Mesh(new BoxGeometry(0.04, 0.03, 1.2), tail); tlBar.position.set(-2.35, 0.92, 0); car.add(tlBar);
  // колёса
  const wheels = [];
  const tireG = new CylinderGeometry(0.42, 0.42, 0.28, 40); tireG.rotateX(Math.PI / 2);
  const rimG = new CylinderGeometry(0.27, 0.27, 0.3, 32); rimG.rotateX(Math.PI / 2);
  const hubG = new TorusGeometry(0.3, 0.025, 8, 40);
  const spokeG = new BoxGeometry(0.05, 0.46, 0.04);
  [[1.4, 1], [1.4, -1], [-1.38, 1], [-1.38, -1]].forEach(([x, s]) => {
    const w = new Group(); w.position.set(x, 0.42, s * 0.8);
    w.add(new Mesh(tireG, black)); w.add(new Mesh(rimG, metal));
    const h = new Mesh(hubG, yellow); h.position.z = s * 0.15; w.add(h);
    for (let i = 0; i < 5; i++) { const sp = new Mesh(spokeG, metal); sp.rotation.z = i * Math.PI * 2 / 5; sp.position.z = s * 0.155; w.add(sp); }
    car.add(w); wheels.push(w);
  });
  // мягкая тень
  const sc = document.createElement('canvas'); sc.width = sc.height = 128; const sx = sc.getContext('2d');
  const grd = sx.createRadialGradient(64, 64, 4, 64, 64, 64); grd.addColorStop(0, 'rgba(0,0,0,.75)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
  sx.fillStyle = grd; sx.fillRect(0, 0, 128, 128);
  const shadow = new Mesh(new CircleGeometry(1, 48), new MeshBasicMaterial({ map: new CanvasTexture(sc), transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2; shadow.scale.set(3.2, 1.7, 1); shadow.position.y = 0.005; scene.add(shadow);
  // кольцо под машиной
  const ring = new Mesh(new TorusGeometry(2.9, 0.008, 6, 160), new MeshBasicMaterial({ color: 0xffc20e, transparent: true, opacity: 0.45 }));
  ring.rotation.x = Math.PI / 2; ring.position.y = 0.01; scene.add(ring);

  // точки на узлах
  const layer = root.querySelector('.car-pts');
  const pts = data.map((d, i) => {
    const el = document.createElement('button');
    el.type = 'button'; el.className = 'car-pt'; el.setAttribute('aria-label', d.l); el.dataset.i = i;
    el.innerHTML = '<i></i><span></span>'; el.querySelector('span').textContent = d.l;
    el.addEventListener('click', () => select(i, true));
    layer.appendChild(el);
    return { el, v: new Vector3(d.p[0], d.p[1], d.p[2]) };
  });
  let cur = -1, aim = null;
  function select(i, user) {
    cur = i; pts.forEach((p, k) => p.el.classList.toggle('on', k === i));
    onSelect(i, user);
    if (user) { controls.autoRotate = false; const d = data[i]; aim = Math.atan2(d.cam[2], d.cam[0]); }
  }

  let wdt = 0, hgt = 0;
  function size() {
    const rc = root.getBoundingClientRect(); wdt = rc.width; hgt = rc.height;
    renderer.setSize(wdt, hgt, false); camera.aspect = wdt / hgt;
    camera.fov = wdt < 600 ? 35 : 30; camera.updateProjectionMatrix();
  }
  size(); addEventListener('resize', size);
  const tmp = new Vector3();
  let visible = true, raf = 0, t0 = performance.now();
  new IntersectionObserver(es => { visible = es[0].isIntersecting; if (visible && !raf) raf = requestAnimationFrame(loop); }).observe(root);
  function loop(now) {
    raf = 0; if (!visible || document.hidden) return;
    const dt = Math.min((now - t0) / 1000, 0.05); t0 = now;
    if (aim !== null) { // плавно поворачиваем камеру к выбранному узлу
      const off = camera.position.clone().sub(controls.target); const rr = Math.hypot(off.x, off.z);
      let a = Math.atan2(off.z, off.x); let da = MathUtils.euclideanModulo(aim - a + Math.PI, Math.PI * 2) - Math.PI;
      if (Math.abs(da) < 0.01) aim = null; else { a += da * Math.min(1, dt * 4); off.x = Math.cos(a) * rr; off.z = Math.sin(a) * rr; camera.position.copy(controls.target).add(off); }
    }
    controls.update();
    wheels.forEach(w => { w.rotation.z -= dt * 0.6; });
    renderer.render(scene, camera);
    pts.forEach(p => {
      tmp.copy(p.v).project(camera);
      const x = (tmp.x * 0.5 + 0.5) * wdt, y = (-tmp.y * 0.5 + 0.5) * hgt;
      p.el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
      const lf = x > wdt * 0.58; if (lf !== p.lf) { p.lf = lf; p.el.classList.toggle('lf', lf); }
    });
    raf = requestAnimationFrame(loop);
  }
  raf = requestAnimationFrame(loop);
  document.addEventListener('visibilitychange', () => { if (!document.hidden && !raf) { t0 = performance.now(); raf = requestAnimationFrame(loop); } });
  select(0, false);
  root.classList.add('car-on');
  return { select };
}
