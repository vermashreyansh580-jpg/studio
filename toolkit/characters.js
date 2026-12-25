// Classic R6 blocky Roblox character builder with crisp 1024x1024 face overlays & accessories
import * as THREE from '/toolkit/node_modules/three/build/three.module.js';

const FACE_CACHE = new Map();
const LOADER = new THREE.TextureLoader();

export function preloadFaces(names) {
  return Promise.all(
    names.map((name) => new Promise((resolve) => {
      if (FACE_CACHE.has(name)) return resolve();
      LOADER.load(`/assets/faces/${name}.png`, (tex) => {
        tex.colorSpace = THREE.SRGBColorSpace;
        tex.minFilter = THREE.LinearFilter;
        tex.magFilter = THREE.LinearFilter;
        tex.generateMipmaps = false;
        FACE_CACHE.set(name, tex);
        resolve();
      }, undefined, () => resolve());
    }))
  );
}

function mat(color, rough = 0.42, metal = 0.05) {
  return new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
}

function box(w, h, d, m, x = 0, y = 0, z = 0) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

/**
 * Exact R6 proportions (total height = 5.0 studs, feet sit cleanly at y = 0):
 * Legs: 1.0 x 2.0 x 1.0 (hip pivot at y = 2.0)
 * Torso: 2.0 x 2.0 x 1.0 (center y = 3.0)
 * Arms: 1.0 x 2.0 x 1.0 (shoulder pivot at y = 3.8, x = ±1.5)
 * Head: 1.25 rounded classic cylinder/blocky Roblox head (neck pivot at y = 4.0)
 */
export function buildR6Char(cfg) {
  const root = new THREE.Group();
  root.name = cfg.id;

  const skin = mat(cfg.skin ?? 0xf3cba1, 0.40, 0.02);
  const shirt = mat(cfg.shirt ?? 0xd93838, 0.48, 0.03);
  const pants = mat(cfg.pants ?? 0x263248, 0.52, 0.02);
  const shoe = mat(cfg.shoe ?? 0x222630, 0.46, 0.05);
  const hairM = mat(cfg.hairColor ?? 0x4a2e1a, 0.45, 0.03);

  // Inner body scaled uniformly around feet (y = 0) so lying/growing never sinks!
  const body = new THREE.Group();
  root.add(body);

  // Torso
  const torso = new THREE.Group();
  torso.position.set(0, 3.0, 0);
  body.add(torso);
  const torsoMesh = box(2.0, 2.0, 1.0, shirt);
  torso.add(torsoMesh);

  // Optional hoodie pocket / tie / sash / apron / green 0-lies pin!
  if (cfg.hoodie) {
    torso.add(box(1.15, 0.65, 0.14, mat(shiftColor(cfg.shirt, -22), 0.5), 0, -0.42, 0.50));
    torso.add(box(0.08, 0.62, 0.06, mat(0xf8fafc, 0.4), -0.22, 0.48, 0.52));
    torso.add(box(0.08, 0.62, 0.06, mat(0xf8fafc, 0.4), 0.22, 0.48, 0.52));
  }
  if (cfg.sash) {
    const sash = box(2.12, 0.34, 1.12, mat(cfg.sash, 0.35, 0.12), 0, 0.02, 0);
    sash.rotation.z = -0.55;
    torso.add(sash);
  }
  if (cfg.tie) {
    torso.add(box(0.28, 1.25, 0.08, mat(cfg.tie, 0.35), 0, 0.05, 0.52));
    torso.add(box(0.75, 0.45, 0.06, mat(0xf8fafc, 0.4), 0, 0.62, 0.51));
  }
  if (cfg.apron) {
    torso.add(box(1.68, 1.55, 0.10, mat(cfg.apron, 0.52), 0, -0.22, 0.51));
    torso.add(box(0.85, 0.48, 0.08, mat(0xffffff, 0.48), 0, 0.72, 0.51));
  }
  if (cfg.pin) {
    // Mia's planted tiny green "0 LIES" badge pin!
    const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 0.08, 20), mat(0x22c55e, 0.25, 0.35));
    pin.rotation.x = Math.PI / 2;
    pin.position.set(0.55, 0.52, 0.54);
    torso.add(pin);
    const pinRim = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.05, 20), mat(0xfacc15, 0.2, 0.7));
    pinRim.rotation.x = Math.PI / 2;
    pinRim.position.set(0.55, 0.52, 0.52);
    torso.add(pinRim);
  }

  // Head pivot (neck sits at y = 4.0)
  const headPivot = new THREE.Group();
  headPivot.position.set(0, 4.0, 0);
  body.add(headPivot);

  // Classic smooth Roblox head shape (slightly rounded vertical cylinder with cap bevels)
  const headGeo = new THREE.CylinderGeometry(0.64, 0.64, 1.18, 24);
  const headMesh = new THREE.Mesh(headGeo, skin);
  headMesh.position.set(0, 0.62, 0);
  headMesh.castShadow = true;
  headMesh.receiveShadow = true;
  headPivot.add(headMesh);
  // Top & bottom head rounds
  const capGeo = new THREE.SphereGeometry(0.64, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.42);
  const topCap = new THREE.Mesh(capGeo, skin);
  topCap.scale.set(1, 0.38, 1);
  topCap.position.set(0, 1.16, 0);
  headPivot.add(topCap);

  // Crisp SurfaceGui-style face card floating just in front of +Z face
  const faceMat = new THREE.MeshBasicMaterial({
    map: FACE_CACHE.get(cfg.defaultFace ?? 'm_neutral') ?? null,
    transparent: true,
    alphaTest: 0.04,
    depthWrite: false,
  });
  const facePlane = new THREE.Mesh(new THREE.PlaneGeometry(1.18, 1.18), faceMat);
  facePlane.position.set(0, 0.61, 0.655);
  headPivot.add(facePlane);

  // Accessories / Hair (keeping face 100% open & readable!)
  if (cfg.cap) {
    const capM = mat(cfg.cap, 0.38, 0.04);
    headPivot.add(box(1.36, 0.38, 1.38, capM, 0, 1.24, 0.0));
    headPivot.add(box(1.22, 0.12, 0.62, capM, 0, 1.07, 0.72));
    // Hair peeks beneath sides/back
    headPivot.add(box(1.34, 0.42, 0.55, hairM, 0, 0.90, -0.45));
    headPivot.add(box(0.24, 0.35, 0.70, hairM, -0.58, 0.92, -0.18));
    headPivot.add(box(0.24, 0.35, 0.70, hairM, 0.58, 0.92, -0.18));
  } else if (cfg.hair === 'ponytail') {
    headPivot.add(box(1.38, 0.44, 1.38, hairM, 0, 1.20, -0.05));
    headPivot.add(box(1.40, 0.78, 0.52, hairM, 0, 0.85, -0.46));
    headPivot.add(box(0.26, 0.65, 0.42, hairM, -0.60, 0.78, -0.14));
    headPivot.add(box(0.26, 0.65, 0.42, hairM, 0.60, 0.78, -0.14));
    // Bouncy ponytail in back
    const tail = box(0.46, 0.92, 0.44, hairM, 0, 0.72, -0.84);
    tail.rotation.x = 0.25;
    headPivot.add(tail);
    headPivot.add(box(0.48, 0.16, 0.48, mat(0xc084fc, 0.35), 0, 1.06, -0.76));
  } else if (cfg.hair === 'spiky') {
    headPivot.add(box(1.38, 0.38, 1.38, hairM, 0, 1.22, -0.02));
    for (let i = -1; i <= 1; i++) {
      const sp = box(0.36, 0.44, 0.36, hairM, i * 0.36, 1.46, 0.18 - Math.abs(i) * 0.1);
      sp.rotation.x = -0.35;
      headPivot.add(sp);
    }
    headPivot.add(box(1.36, 0.55, 0.46, hairM, 0, 0.88, -0.48));
  } else if (cfg.hair === 'short') {
    headPivot.add(box(1.36, 0.38, 1.34, hairM, 0, 1.22, -0.06));
    headPivot.add(box(1.38, 0.56, 0.48, hairM, 0, 0.86, -0.46));
  }

  if (cfg.hat === 'tophat') {
    const hm = mat(0x16181f, 0.36, 0.12);
    headPivot.add(box(1.92, 0.14, 1.92, hm, 0, 1.26, 0));
    headPivot.add(box(1.24, 1.18, 1.24, hm, 0, 1.88, 0));
    headPivot.add(box(1.28, 0.24, 1.28, mat(0xdc2626, 0.32), 0, 1.46, 0));
    headPivot.add(box(1.36, 0.50, 0.46, hairM, 0, 0.88, -0.46));
  } else if (cfg.hat === 'chef') {
    const wm = mat(0xfdfbf7, 0.55);
    headPivot.add(box(1.38, 0.52, 1.38, wm, 0, 1.42, 0));
    const puff = new THREE.Mesh(new THREE.SphereGeometry(0.86, 16, 12), wm);
    puff.scale.set(1.05, 0.65, 1.05);
    puff.position.set(0, 1.82, 0);
    puff.castShadow = true;
    headPivot.add(puff);
  } else if (cfg.hat === 'press') {
    const cm = mat(0x0f766e, 0.40);
    headPivot.add(box(1.36, 0.38, 1.38, cm, 0, 1.24, 0));
    headPivot.add(box(1.24, 0.12, 0.60, cm, 0, 1.07, 0.70));
  }

  // Arms (shoulder pivots at y = 3.85 so swings pivot cleanly from shoulder)
  function makeArm(xSign) {
    const pivot = new THREE.Group();
    pivot.position.set(xSign * 1.5, 3.85, 0);
    // Sleeve upper 1.25 + skin forearm/hand 0.75
    pivot.add(box(0.98, 1.25, 0.98, shirt, 0, -0.52, 0));
    pivot.add(box(0.96, 0.75, 0.96, skin, 0, -1.52, 0));
    body.add(pivot);
    return pivot;
  }
  const lArm = makeArm(-1);
  const rArm = makeArm(1);

  // Legs (hip pivots at y = 2.0)
  function makeLeg(xSign) {
    const pivot = new THREE.Group();
    pivot.position.set(xSign * 0.52, 2.0, 0);
    pivot.add(box(0.96, 1.62, 0.96, pants, 0, -0.81, 0));
    pivot.add(box(0.98, 0.38, 1.04, shoe, 0, -1.81, 0.03));
    body.add(pivot);
    return pivot;
  }
  const lLeg = makeLeg(-1);
  const rLeg = makeLeg(1);

  // Held prop slot on right hand (grip at end of arm!)
  const rHandSlot = new THREE.Group();
  rHandSlot.position.set(0, -1.85, 0.28);
  rArm.add(rHandSlot);

  if (cfg.prop === 'bread') {
    // Burnt bread loaf for Baker Bob
    const loaf = box(0.75, 0.58, 1.25, mat(0x2d241f, 0.85), 0, 0.1, 0.45);
    rHandSlot.add(loaf);
    const crust = box(0.70, 0.18, 1.15, mat(0x1b1512, 0.92), 0, 0.36, 0.45);
    rHandSlot.add(crust);
  } else if (cfg.prop === 'mic') {
    rHandSlot.add(box(0.18, 0.95, 0.18, mat(0x1f2937, 0.35), 0, 0.25, 0.15));
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.24, 14, 12), mat(0x374151, 0.6));
    head.position.set(0, 0.82, 0.15);
    rHandSlot.add(head);
  } else if (cfg.prop === 'watch') {
    rArm.add(box(1.06, 0.26, 1.06, mat(0xfacc15, 0.2, 0.8), 0, -1.42, 0));
  }

  let currentFace = cfg.defaultFace ?? 'm_neutral';
  function setFace(name) {
    if (name === currentFace) return;
    const tex = FACE_CACHE.get(name);
    if (tex) {
      faceMat.map = tex;
      faceMat.needsUpdate = true;
      currentFace = name;
    }
  }

  return {
    id: cfg.id,
    variant: cfg.variant ?? 'm',
    root,
    body,
    torso,
    headPivot,
    lArm,
    rArm,
    lLeg,
    rLeg,
    rHandSlot,
    setFace,
    getHeadWorldPos(target = new THREE.Vector3()) {
      return headPivot.localToWorld(target.set(0, 0.62, 0));
    },
    getEyeWorldHeight() {
      return root.position.y + 4.62 * root.scale.y;
    },
  };
}

function shiftColor(hex, delta) {
  const r = Math.max(0, Math.min(255, ((hex >> 16) & 255) + delta));
  const g = Math.max(0, Math.min(255, ((hex >> 8) & 255) + delta));
  const b = Math.max(0, Math.min(255, (hex & 255) + delta));
  return (r << 16) | (g << 8) | b;
}
