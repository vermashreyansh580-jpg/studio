// Pure deterministic frame(t) 3D Roblox-style story engine modeled on laSenu/roblox-in-this-town
import * as THREE from '/toolkit/node_modules/three/build/three.module.js';
import { buildWorld } from '/toolkit/world.js';
import { buildR6Char, preloadFaces } from '/toolkit/characters.js';

const params = new URLSearchParams(location.search);
const WIDTH = parseInt(params.get('w') || '1080', 10);
const HEIGHT = parseInt(params.get('h') || '1920', 10);

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setSize(WIDTH, HEIGHT);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x6bb6f5);
scene.fog = new THREE.Fog(0x9bd0fa, 95, 250);

const camera = new THREE.PerspectiveCamera(58, WIDTH / HEIGHT, 0.25, 450);

// Warm afternoon lighting (viral_patterns.md: bright/natural look, sat 0.45-0.75, no muddy darks!)
const hemi = new THREE.HemisphereLight(0xd9eeff, 0x7b6344, 0.92);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff1d4, 1.85);
sun.position.set(45, 78, 52);
sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024);
sun.shadow.camera.near = 10;
sun.shadow.camera.far = 260;
const d = 80;
sun.shadow.camera.left = -d;
sun.shadow.camera.right = d;
sun.shadow.camera.top = d;
sun.shadow.camera.bottom = -d;
sun.shadow.bias = -0.0005;
scene.add(sun);
scene.add(sun.target);

// Subtle cool rim fill opposite sun so characters pop off backgrounds
const rim = new THREE.DirectionalLight(0xaad2ff, 0.45);
rim.position.set(-40, 35, -35);
scene.add(rim);

const world = buildWorld(scene);

// Face set preload (all 40 expressions)
const EXPRS = [
  'neutral', 'talk_a', 'talk_b', 'talk_c', 'blink',
  'smile', 'grin', 'happy', 'laugh', 'smug',
  'suspicious', 'bored', 'worried', 'angry', 'evil',
  'shocked', 'scared', 'surprised', 'confused', 'blush',
];
const ALL_FACES = EXPRS.flatMap((e) => [`m_${e}`, `f_${e}`]);

let CAST = {};
let EXTRAS = [];
let PLAN = null;
let READY = false;

// --- Math helpers from pipeline.md section 3 (yaw/pitch angle blending!) ---
function dirToAngles(dx, dy, dz) {
  const mag = Math.hypot(dx, dy, dz) || 1;
  return [Math.atan2(-dx, -dz), Math.asin(Math.max(-1, Math.min(1, dy / mag)))];
}

function lerpAngle(a, b, u) {
  const diff = (((b - a + Math.PI) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
  return a + diff * u;
}

function smoothstep(u) {
  u = Math.max(0, Math.min(1, u));
  return u * u * (3 - 2 * u);
}

// Elastic overshoot for comedic Roblox growth!
function easeOutBack(u) {
  u = Math.max(0, Math.min(1, u));
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);
}

function setCharPose(ch, pose, t, seed = 0) {
  // Always reset rotations first (pure function of t!)
  ch.body.position.set(0, 0, 0);
  ch.body.rotation.set(0, 0, 0);
  ch.headPivot.rotation.set(0, 0, 0);
  ch.lArm.rotation.set(0, 0, 0);
  ch.rArm.rotation.set(0, 0, 0);
  ch.lLeg.rotation.set(0, 0, 0);
  ch.rLeg.rotation.set(0, 0, 0);

  const breathe = Math.sin(t * 2.4 + seed) * 0.03;
  ch.lArm.rotation.z = -0.06 - breathe;
  ch.rArm.rotation.z = 0.06 + breathe;
  ch.headPivot.rotation.y = Math.sin(t * 0.9 + seed) * 0.06;

  if (pose === 'walk') {
    const ph = t * 7.8 + seed;
    const sw = Math.sin(ph) * 0.62;
    ch.lLeg.rotation.x = sw;
    ch.rLeg.rotation.x = -sw;
    ch.lArm.rotation.x = -sw * 0.85;
    ch.rArm.rotation.x = sw * 0.85;
    ch.body.position.y = Math.abs(Math.cos(ph)) * 0.16;
  } else if (pose === 'wave') {
    ch.rArm.rotation.z = 2.65 + Math.sin(t * 10 + seed) * 0.32;
    ch.rArm.rotation.x = -0.25;
  } else if (pose === 'cheer') {
    const bounce = Math.abs(Math.sin(t * 7.5 + seed)) * 0.45;
    ch.body.position.y = bounce;
    ch.lArm.rotation.x = -2.75;
    ch.rArm.rotation.x = -2.75;
    ch.lArm.rotation.z = -0.28 + Math.sin(t * 11 + seed) * 0.14;
    ch.rArm.rotation.z = 0.28 - Math.sin(t * 11 + seed) * 0.14;
  } else if (pose === 'shock') {
    ch.lArm.rotation.x = -1.75;
    ch.rArm.rotation.x = -1.75;
    ch.lArm.rotation.z = -0.52;
    ch.rArm.rotation.z = 0.52;
    ch.body.rotation.x = -0.14;
  } else if (pose === 'point') {
    ch.rArm.rotation.x = -1.52;
    ch.rArm.rotation.z = 0.05;
    ch.torso.rotation.y = 0.15;
  } else if (pose === 'angry_point') {
    ch.rArm.rotation.x = -1.58 + Math.sin(t * 14) * 0.08;
    ch.lArm.rotation.z = -0.45;
    ch.lArm.rotation.x = -0.3;
    ch.body.rotation.x = 0.12;
  } else if (pose === 'hold_trophy') {
    ch.lArm.rotation.x = -1.55;
    ch.rArm.rotation.x = -1.55;
    ch.lArm.rotation.z = 0.28;
    ch.rArm.rotation.z = -0.28;
  } else if (pose === 'mic') {
    ch.rArm.rotation.x = -1.25;
    ch.rArm.rotation.z = -0.22;
  } else if (pose === 'sleep') {
    // Lying down on park bench / ground rotated about feet (animation_and_effects.md 1)
    ch.body.rotation.x = -Math.PI / 2;
    ch.body.position.set(0, 0.55, 1.5);
  } else if (pose === 'brew') {
    // Barista activity loop
    ch.rArm.rotation.x = -1.1 + Math.sin(t * 4.5 + seed) * 0.28;
    ch.lArm.rotation.x = -0.8 + Math.cos(t * 3.8 + seed) * 0.18;
  } else if (pose === 'shrug') {
    ch.lArm.rotation.z = -0.95;
    ch.rArm.rotation.z = 0.95;
    ch.lArm.rotation.x = -0.35;
    ch.rArm.rotation.x = -0.35;
    ch.headPivot.rotation.z = 0.12;
  } else if (pose === 'cross') {
    ch.lArm.rotation.x = -1.15;
    ch.rArm.rotation.x = -1.15;
    ch.lArm.rotation.z = 0.48;
    ch.rArm.rotation.z = -0.48;
  } else if (pose === 'rocket_up') {
    ch.lArm.rotation.x = -2.85;
    ch.rArm.rotation.x = -2.85;
    ch.lLeg.rotation.x = Math.sin(t * 16) * 0.35;
    ch.rLeg.rotation.x = -Math.sin(t * 16) * 0.35;
  } else if (pose === 'sip') {
    ch.rArm.rotation.x = -1.35 + Math.max(0, Math.sin(t * 1.4 + seed)) * -0.45;
  } else if (pose === 'sit') {
    ch.lLeg.rotation.x = -Math.PI / 2 + 0.1;
    ch.rLeg.rotation.x = -Math.PI / 2 + 0.1;
    ch.body.position.y = -0.9;
  } else {
    ch.torso.rotation.y = 0;
  }
}

function evalTrack(keys, t, fallback) {
  if (!keys || keys.length === 0) return fallback;
  if (t <= keys[0].t) return keys[0].v;
  if (t >= keys[keys.length - 1].t) return keys[keys.length - 1].v;
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (t >= a.t && t <= b.t) {
      if (b.ease === 'step') return a.v;
      const u = (t - a.t) / Math.max(1e-4, b.t - a.t);
      const ease = a.ease === 'back' ? easeOutBack(u) : (a.ease === 'linear' ? u : smoothstep(u));
      if (typeof a.v === 'number') return a.v + (b.v - a.v) * ease;
      if (Array.isArray(a.v)) return a.v.map((x, idx) => x + (b.v[idx] - x) * ease);
      return a.v;
    }
  }
  return keys[keys.length - 1].v;
}

function evalStep(keys, t, fallback) {
  if (!keys || keys.length === 0) return fallback;
  let cur = keys[0].v ?? fallback;
  for (const k of keys) {
    if (t >= k.t) cur = k.v;
    else break;
  }
  return cur;
}

function projectPoint(vec) {
  const v = vec.clone().project(camera);
  return {
    x: (v.x * 0.5 + 0.5) * WIDTH,
    y: (-v.y * 0.5 + 0.5) * HEIGHT,
    z: v.z,
  };
}

function updatePlaceLighting(place) {
  if (place === 'cafe') {
    scene.background.setHex(0x8bc9ff);
    scene.fog.color.setHex(0xfaecd6);
    scene.fog.near = 40; scene.fog.far = 120;
    sun.position.set(140, 50, 48);
    sun.target.position.set(120, 0, 0);
    sun.intensity = 1.05;
    hemi.intensity = 0.88;
  } else if (place === 'town_hall') {
    scene.background.setHex(0x5faeff);
    scene.fog.color.setHex(0xa8d4ff);
    scene.fog.near = 90; scene.fog.far = 260;
    sun.position.set(-80, 75, 58);
    sun.target.position.set(-120, 0, -4);
    sun.intensity = 1.95;
    hemi.intensity = 0.96;
  } else {
    scene.background.setHex(0x63b3fa);
    scene.fog.color.setHex(0xa7d6fc);
    scene.fog.near = 90; scene.fog.far = 250;
    sun.position.set(42, 74, 54);
    sun.target.position.set(0, 0, -8);
    sun.intensity = 1.9;
    hemi.intensity = 0.95;
  }
  sun.target.updateMatrixWorld();
}

function updateWorldDynamics(t, place) {
  // Moving background cars on Main Street
  const car1x = -55 + ((t * 11.5) % 110);
  world.movingCar1.position.set(car1x, 0, -7.2);
  const car2x = 55 - ((t * 9.0 + 30) % 110);
  world.movingCar2.position.set(car2x, 0, -1.8);

  // Cloud gentle drift
  for (let i = 0; i < world.clouds.length; i++) {
    world.clouds[i].position.x += 0; // pure function of t below
  }

  // Trophy anchor: pedestal OR carried by Mia after award time!
  const awardT = PLAN.events?.trophy_given ?? 999;
  const mia = CAST.mia;
  if (place === 'town_hall' && mia && t >= awardT) {
    const pos = mia.root.position;
    const sc = mia.root.scale.y;
    world.trophy.position.set(pos.x + 120, pos.y + 3.1 * sc, pos.z + 1.45 * sc);
    world.trophy.rotation.y = t * 1.8;
    world.trophy.scale.setScalar(0.85);
  } else {
    world.trophy.position.set(3.4, 4.2 + Math.sin(t * 2.5) * 0.12, -5.6);
    world.trophy.rotation.y = t * 1.2;
    world.trophy.scale.setScalar(1.0);
  }

  // Breakable town streetlight beside Mayor Greg when he shoots to 120 FT!
  const breakT = PLAN.events?.lamp_break ?? 999;
  if (t >= breakT) {
    const dt = t - breakT;
    const snap = Math.min(1.0, dt * 3.2);
    world.breakLamp.group.rotation.z = -1.25 * snap * snap;
    world.breakLamp.bulb.material.emissiveIntensity = (dt < 0.25 && Math.floor(dt * 30) % 2 === 0) ? 4.0 : 0.1;
    // Solid glowing spark cubes flying outward and shrinking (NO transparency flicker!)
    for (let i = 0; i < world.sparks.length; i++) {
      if (dt < 1.1) {
        const ang = (i / world.sparks.length) * Math.PI * 2 + 0.4;
        const spd = 6.5 + (i % 4) * 2.8;
        const vx = Math.cos(ang) * spd;
        const vz = Math.sin(ang) * spd * 0.7;
        const vy = 7.0 + (i % 3) * 3.5;
        world.sparks[i].position.set(
          11.2 + vx * dt,
          15.5 + vy * dt - 14.0 * dt * dt,
          -6.5 + vz * dt
        );
        world.sparks[i].rotation.set(dt * 8 + i, dt * 6, i);
        const s = Math.max(0.001, (1.0 - dt / 1.1) * 1.1);
        world.sparks[i].scale.setScalar(s);
      } else {
        world.sparks[i].scale.setScalar(0.001);
      }
    }
  } else {
    world.breakLamp.group.rotation.z = 0;
    world.breakLamp.bulb.material.emissiveIntensity = 1.5;
    for (const sp of world.sparks) sp.scale.setScalar(0.001);
  }
}

window.loadPlan = async function loadPlan(planObj) {
  PLAN = planObj;
  await preloadFaces(ALL_FACES);

  // Clear previous cast if reloaded
  for (const k of Object.keys(CAST)) scene.remove(CAST[k].root);
  for (const e of EXTRAS) scene.remove(e.root);
  CAST = {}; EXTRAS = [];

  for (const cCfg of PLAN.cast) {
    const ch = buildR6Char(cCfg);
    scene.add(ch.root);
    CAST[cCfg.id] = ch;
  }

  for (const eCfg of PLAN.extras || []) {
    const ch = buildR6Char(eCfg);
    scene.add(ch.root);
    EXTRAS.push({ ch, cfg: eCfg });
  }

  // Warm-up render so WebGL compiles all shaders & swaps textures cleanly
  READY = true;
  window.renderFrame(0);
  return { ok: true, castCount: Object.keys(CAST).length, extrasCount: EXTRAS.length };
};

window.renderFrame = function renderFrame(t) {
  if (!READY || !PLAN) return null;

  // Pick active shot
  let shot = PLAN.shots[PLAN.shots.length - 1];
  for (const s of PLAN.shots) {
    if (t >= s.from && t < s.to) { shot = s; break; }
  }
  const place = shot.place;
  updatePlaceLighting(place);

  // Pose main cast deterministically
  for (const cCfg of PLAN.cast) {
    const ch = CAST[cCfg.id];
    const tr = PLAN.tracks[cCfg.id];
    if (!tr || (tr.hideIn && tr.hideIn.includes(place))) {
      ch.root.visible = false;
      continue;
    }
    const visPlace = evalStep(tr.place, t, tr.defaultPlace || 'main_street');
    if (visPlace !== place) {
      ch.root.visible = false;
      continue;
    }
    ch.root.visible = true;
    const pos = evalTrack(tr.pos, t, [0, 0, 0]);
    const yaw = evalTrack(tr.yaw, t, 0);
    const sc = evalTrack(tr.scale, t, 1.0);
    const pose = evalStep(tr.pose, t, 'idle');
    let expr = evalStep(tr.face, t, 'neutral');
    const speaking = evalStep(tr.talk, t, false);

    // Subtle natural blinks every ~3.2s unless big expression
    const bigExprs = new Set(['shocked', 'scared', 'angry', 'evil', 'laugh', 'surprised']);
    if (!bigExprs.has(expr)) {
      if (speaking) {
        const shapes = ['talk_a', 'talk_b', 'talk_c', 'smile'];
        expr = shapes[Math.floor(t / 0.12) % shapes.length];
      } else if (((t + (cCfg.seed || 0) * 1.13) % 3.4) < 0.13) {
        expr = 'blink';
      }
    }
    ch.root.position.set(pos[0], pos[1], pos[2]);
    ch.root.rotation.set(0, yaw, 0);
    ch.root.scale.setScalar(sc);
    setCharPose(ch, pose, t, cCfg.seed || 0);
    ch.setFace(`${ch.variant}_${expr}`);
  }

  // Pose living extras (staggered phase, calm background loop, crowd reacts on big events!)
  const crowdCheerT = PLAN.events?.crowd_cheer ?? 999;
  const crowdShockT = PLAN.events?.lamp_break ?? 999;
  for (let i = 0; i < EXTRAS.length; i++) {
    const { ch, cfg } = EXTRAS[i];
    if (cfg.place !== place) { ch.root.visible = false; continue; }
    ch.root.visible = true;
    if (cfg.walkPath) {
      const sp = cfg.speed || 3.4;
      const [x0, z0, x1, z1] = cfg.walkPath;
      const dist = Math.hypot(x1 - x0, z1 - z0) || 1;
      const cycle = ((t * sp + i * 7.3) % (dist * 2));
      const fwd = cycle <= dist;
      const u = (fwd ? cycle : (dist * 2 - cycle)) / dist;
      ch.root.position.set(x0 + (x1 - x0) * u, cfg.y || 0, z0 + (z1 - z0) * u);
      ch.root.rotation.y = Math.atan2(fwd ? (x1 - x0) : (x0 - x1), fwd ? (z1 - z0) : (z0 - z1));
      setCharPose(ch, 'walk', t, i * 1.7);
      ch.setFace(`${ch.variant}_neutral`);
    } else {
      ch.root.position.set(cfg.pos[0], cfg.pos[1] || 0, cfg.pos[2]);
      ch.root.rotation.y = cfg.yaw || 0;
      let pose = cfg.pose || 'idle';
      let ex = cfg.face || 'neutral';
      if (place === 'town_hall' && t >= crowdCheerT) {
        pose = 'cheer'; ex = 'grin';
      } else if (place === 'town_hall' && t >= crowdShockT && t < crowdCheerT) {
        pose = 'shock'; ex = 'shocked';
      }
      setCharPose(ch, pose, t, i * 2.1);
      ch.setFace(`${ch.variant}_${ex}`);
    }
  }

  updateWorldDynamics(t, place);

  // Camera route with yaw/pitch angle blending (pipeline.md section 3!)
  const uRaw = (t - shot.from) / Math.max(0.05, shot.to - shot.from);
  const u = shot.ease === 'linear' ? Math.max(0, Math.min(1, uRaw)) : smoothstep(uRaw);
  const cp = [
    shot.fromPos[0] + (shot.toPos[0] - shot.fromPos[0]) * u,
    shot.fromPos[1] + (shot.toPos[1] - shot.fromPos[1]) * u,
    shot.fromPos[2] + (shot.toPos[2] - shot.fromPos[2]) * u,
  ];
  const [y1, p1] = dirToAngles(shot.fromLook[0] - shot.fromPos[0], shot.fromLook[1] - shot.fromPos[1], shot.fromLook[2] - shot.fromPos[2]);
  const [y2, p2] = dirToAngles(shot.toLook[0] - shot.toPos[0], shot.toLook[1] - shot.toPos[1], shot.toLook[2] - shot.toPos[2]);
  const yaw = lerpAngle(y1, y2, u);
  const pitch = p1 + (p2 - p1) * u;

  // Impact micro-shake decays over 0.45s
  let shX = 0, shY = 0;
  for (const st of PLAN.shakes || []) {
    if (t >= st && t < st + 0.5) {
      const k = Math.exp(-(t - st) * 7.5) * 0.45;
      shX += Math.sin(t * 72) * k;
      shY += Math.cos(t * 89) * k;
    }
  }

  const fov = (shot.fromFov ?? 58) + ((shot.toFov ?? shot.fromFov ?? 58) - (shot.fromFov ?? 58)) * u;
  camera.fov = fov;
  camera.position.set(cp[0] + shX, cp[1] + shY, cp[2]);
  const dirX = -Math.sin(yaw) * Math.cos(pitch);
  const dirY = Math.sin(pitch);
  const dirZ = -Math.cos(yaw) * Math.cos(pitch);
  camera.lookAt(cp[0] + dirX * 20 + shX, cp[1] + dirY * 20 + shY, cp[2] + dirZ * 20);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();

  // Compute exact world matrices before rendering & projecting heads for QA composition check
  scene.updateMatrixWorld(true);
  renderer.render(scene, camera);

  // Measure visible heads (camera_and_shots.md 1b & pipeline.md 9!)
  const heads = {};
  let visibleCount = 0;
  let biggestHeadShare = 0;
  for (const id of Object.keys(CAST)) {
    const ch = CAST[id];
    if (!ch.root.visible) continue;
    const sc = ch.root.scale.y;
    const hc = ch.getHeadWorldPos(new THREE.Vector3());
    const top = hc.clone().add(new THREE.Vector3(0, 0.72 * sc, 0));
    const bot = hc.clone().add(new THREE.Vector3(0, -0.62 * sc, 0));
    const pC = projectPoint(hc);
    const pT = projectPoint(top);
    const pB = projectPoint(bot);
    if (pC.z > -1 && pC.z < 1 && pC.x >= 0 && pC.x <= WIDTH && pC.y >= 0 && pC.y <= HEIGHT) {
      visibleCount++;
      const share = Math.abs(pB.y - pT.y) / HEIGHT;
      if (share > biggestHeadShare) biggestHeadShare = share;
      heads[id] = { x: Math.round(pC.x), y: Math.round(pC.y), topY: Math.round(pT.y), share: Number(share.toFixed(3)) };
    }
  }
  return {
    t: Number(t.toFixed(3)),
    shotId: shot.id,
    place,
    fov: Number(fov.toFixed(1)),
    camY: Number(cp[1].toFixed(2)),
    peopleInFrame: visibleCount,
    biggestHeadShare: Number(biggestHeadShare.toFixed(3)),
    heads,
  };
};
