// Three reusable 3D Roblox-style places with procedural textures, props, lights, and landmarks
import * as THREE from '/toolkit/node_modules/three/build/three.module.js';
import {
  brickTex, plasterTex, cobblestoneTex, roadTex, checkerFloorTex,
  awningTex, grassTex, signTex, heightChartTex, windowTex,
} from '/toolkit/textures.js';

function mStd(colorOrOpts, rough = 0.65, metal = 0.05) {
  if (typeof colorOrOpts === 'object' && !(colorOrOpts instanceof THREE.Color)) {
    return new THREE.MeshStandardMaterial({ roughness: rough, metalness: metal, ...colorOrOpts });
  }
  return new THREE.MeshStandardMaterial({ color: colorOrOpts, roughness: rough, metalness: metal });
}

function addBox(parent, w, h, d, mat, x, y, z, shadow = true) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  mesh.position.set(x, y, z);
  mesh.castShadow = shadow;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

function makeTree(parent, x, z, s = 1.0) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.scale.setScalar(s);
  addBox(g, 1.3, 5.2, 1.3, mStd(0x6e472b, 0.85), 0, 2.6, 0);
  const f1 = mStd(0x3f8a3c, 0.72);
  const f2 = mStd(0x52a648, 0.72);
  addBox(g, 5.4, 2.6, 5.4, f1, 0, 6.2, 0);
  addBox(g, 4.0, 2.4, 4.0, f2, 0.2, 8.2, -0.1);
  addBox(g, 2.5, 1.6, 2.5, f2, -0.2, 9.7, 0.2);
  parent.add(g);
  return g;
}

function makeLampPost(parent, x, z, h = 11) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  const iron = mStd(0x232934, 0.45, 0.55);
  addBox(g, 0.9, 1.2, 0.9, iron, 0, 0.6, 0);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.28, h, 10), iron);
  pole.position.set(0, h / 2 + 0.6, 0);
  pole.castShadow = true;
  g.add(pole);
  addBox(g, 2.2, 0.26, 0.35, iron, 0.9, h + 0.4, 0);
  const bulb = new THREE.Mesh(
    new THREE.BoxGeometry(0.95, 0.45, 0.65),
    new THREE.MeshStandardMaterial({ color: 0xfff3c4, emissive: 0xffd27a, emissiveIntensity: 1.5, roughness: 0.2 })
  );
  bulb.position.set(1.7, h + 0.15, 0);
  g.add(bulb);
  parent.add(g);
  return { group: g, bulb, pole };
}

function makeCar(color = 0x3b82f6) {
  const g = new THREE.Group();
  const bodyM = mStd(color, 0.35, 0.25);
  const glassM = mStd(0x93c5fd, 0.18, 0.45);
  const wheelM = mStd(0x1f2937, 0.8);
  addBox(g, 7.6, 1.5, 3.6, bodyM, 0, 1.35, 0);
  addBox(g, 4.2, 1.4, 3.1, bodyM, -0.3, 2.65, 0);
  addBox(g, 4.35, 0.95, 3.18, glassM, -0.3, 2.68, 0);
  for (const wx of [-2.4, 2.4]) {
    for (const wz of [-1.8, 1.8]) {
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.55, 14), wheelM);
      w.rotation.x = Math.PI / 2;
      w.position.set(wx, 0.75, wz);
      g.add(w);
    }
  }
  // Headlights
  const hl = new THREE.MeshStandardMaterial({ color: 0xfff7d6, emissive: 0xffdf85, emissiveIntensity: 1.2 });
  addBox(g, 0.2, 0.45, 0.65, hl, 3.82, 1.4, -1.1, false);
  addBox(g, 0.2, 0.45, 0.65, hl, 3.82, 1.4, 1.1, false);
  return g;
}

function makeBench(parent, x, z, rotY = 0) {
  const g = new THREE.Group();
  g.position.set(x, 0, z);
  g.rotation.y = rotY;
  const wood = mStd(0x9a6237, 0.7);
  const iron = mStd(0x28303d, 0.5, 0.5);
  addBox(g, 4.2, 0.25, 1.3, wood, 0, 1.2, 0);
  addBox(g, 4.2, 1.2, 0.22, wood, 0, 2.0, -0.55);
  addBox(g, 0.25, 1.2, 1.2, iron, -1.7, 0.6, 0);
  addBox(g, 0.25, 1.2, 1.2, iron, 1.7, 0.6, 0);
  parent.add(g);
}

function makeCloudCluster(parent, x, y, z, s = 1.0) {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  g.scale.setScalar(s);
  const cm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95, metalness: 0.0, emissive: 0xe6f0ff, emissiveIntensity: 0.18 });
  addBox(g, 11, 3.2, 6.5, cm, 0, 0, 0, false);
  addBox(g, 6.8, 3.6, 5.2, cm, -2.5, 2.2, 0.3, false);
  addBox(g, 5.8, 2.8, 4.8, cm, 2.8, 1.8, -0.4, false);
  parent.add(g);
  return g;
}

export function buildWorld(scene) {
  // === PLACE 1: SUNNY TOWN MAIN STREET (origin 0, 0, 0) ===
  const street = new THREE.Group();
  street.name = 'main_street';
  scene.add(street);

  // Grass base & park
  addBox(street, 180, 0.4, 160, mStd({ map: grassTex(18, 16) }, 0.92), 0, -0.2, 0, false);
  // Wide asphalt road running along X (z from -12 to 2)
  const rTex = roadTex();
  rTex.rotation = Math.PI / 2;
  rTex.center.set(0.5, 0.5);
  rTex.repeat.set(1, 5);
  addBox(street, 140, 0.12, 13.5, mStd({ map: rTex }, 0.85), 0, 0.06, -4.5, false);

  // Sidewalks
  const swMat = mStd({ map: cobblestoneTex(14, 2) }, 0.85);
  addBox(street, 140, 0.32, 9.5, swMat, 0, 0.16, 7.0, false); // foreground/building side (+Z)
  addBox(street, 140, 0.32, 7.5, swMat, 0, 0.16, -15.0, false); // park side (-Z)

  // Crosswalk stripes at x = -2
  const whiteM = mStd(0xf4f4f6, 0.78);
  for (let cz = -9.5; cz <= 0.5; cz += 2.2) {
    addBox(street, 4.8, 0.15, 1.0, whiteM, -2, 0.08, cz, false);
  }

  // Background buildings along z = -26 (Park + Tall Town Buildings behind!)
  const bakerWall = mStd({ map: brickTex('#c45f42', '#e8d8c4', 3, 4) }, 0.80);
  const cafeWall = mStd({ map: plasterTex('#f4e2c2', 3, 3) }, 0.76);
  const tallDoorWall = mStd({ map: plasterTex('#dce8f5', 3, 5) }, 0.74);
  const winM = new THREE.MeshStandardMaterial({ map: windowTex(), roughness: 0.25, emissive: 0xffd080, emissiveIntensity: 0.25 });

  // Bakery (left, x = -22, z = -26)
  addBox(street, 20, 18, 12, bakerWall, -22, 9, -26);
  addBox(street, 21, 1.4, 13, mStd(0x7c3424, 0.8), -22, 18.6, -26);
  addBox(street, 13, 3.2, 0.5, mStd({ map: signTex('BAKERY', 'FRESH BREAD', '#431407', '#fde047', '#fb923c') }, 0.45), -22, 14.5, -19.8);
  // Awning on Bakery
  const bakAwning = addBox(street, 18, 0.45, 4.2, mStd({ map: awningTex('#ea580c', '#fff7ed', 5, 1) }, 0.6), -22, 7.2, -18.2);
  bakAwning.rotation.x = 0.28;
  // Bakery tall door (12ft+) & giant windows
  addBox(street, 4.5, 6.2, 0.3, mStd(0x5c2d16, 0.65), -22, 3.1, -19.9);
  for (const wx of [-27.5, -16.5]) addBox(street, 3.8, 3.6, 0.25, winM, wx, 4.2, -19.9);
  for (const wx of [-27.5, -22, -16.5]) addBox(street, 3.2, 3.0, 0.25, winM, wx, 10.6, -19.9);
  // Giant decorative loaf on bakery roof
  addBox(street, 7.5, 3.2, 3.6, mStd(0xc07a38, 0.82), -22, 20.6, -25);

  // Center Iconic "30 FT DOOR" Tall Town Building (x = 0, z = -28)
  addBox(street, 22, 36, 14, tallDoorWall, 0, 18, -28);
  addBox(street, 23, 1.8, 15, mStd(0x334155, 0.7), 0, 36.8, -28);
  // Literally a giant 30-stud doorway for liars!
  addBox(street, 10.5, 29.0, 0.8, mStd(0x1e293b, 0.6), 0, 14.5, -20.8);
  addBox(street, 9.2, 27.6, 0.9, mStd(0x7c5132, 0.65), 0, 13.8, -20.65);
  addBox(street, 12.0, 3.0, 0.5, mStd({ map: signTex('DOOR: 30 FT', 'FOR LIARS ONLY', '#0f172a', '#fde047', '#ef4444') }, 0.4), 0, 31.8, -20.7);
  // Giant painted LIE METER ruler on the pillar right beside the door!
  addBox(street, 3.8, 28, 0.35, mStd({ map: heightChartTex() }, 0.5), 7.8, 14.0, -20.8);

  // Cafe Exterior (right, x = 22, z = -26)
  addBox(street, 20, 16, 12, cafeWall, 22, 8, -26);
  addBox(street, 21, 1.3, 13, mStd(0x991b1b, 0.72), 22, 16.5, -26);
  addBox(street, 12, 3.0, 0.5, mStd({ map: signTex('SUNNY CAFE', '0% LIES GUARANTEED', '#7f1d1d', '#fef08a', '#f8fafc') }, 0.4), 22, 12.8, -19.8);
  const cafeAwn = addBox(street, 18, 0.45, 4.2, mStd({ map: awningTex('#dc2626', '#ffffff', 5, 1) }, 0.6), 22, 6.8, -18.2);
  cafeAwn.rotation.x = 0.28;
  for (const wx of [16.5, 27.5]) addBox(street, 3.8, 3.6, 0.25, winM, wx, 4.0, -19.9);
  addBox(street, 4.2, 6.2, 0.3, mStd(0x4a2a1d, 0.65), 22, 3.1, -19.9);

  // Side park & trees (plus giant Mayor's sleeping park patch behind x = 35..50)
  makeTree(street, -36, -16, 1.15);
  makeTree(street, -12, -16.5, 0.92);
  makeTree(street, 12, -16.5, 0.95);
  makeTree(street, 36, -16, 1.25);
  makeTree(street, -38, 12, 1.1);
  makeTree(street, 38, 12, 1.1);
  makeLampPost(street, -14, -12.5, 10.5);
  makeLampPost(street, 14, -12.5, 10.5);
  makeLampPost(street, -10, 3.2, 10.5);
  makeLampPost(street, 11, 3.2, 10.5);
  makeBench(street, -6, -15.5, 0);
  makeBench(street, 6, -15.5, 0);

  // Parked & moving cars
  const parked1 = makeCar(0xef4444);
  parked1.position.set(-28, 0, -2.2);
  street.add(parked1);
  const movingCar1 = makeCar(0x2563eb);
  movingCar1.position.set(-20, 0, -7.2);
  street.add(movingCar1);
  const movingCar2 = makeCar(0xfacc15);
  movingCar2.position.set(22, 0, -1.8);
  movingCar2.rotation.y = Math.PI;
  street.add(movingCar2);

  // Fluffy clouds high above Main Street
  makeCloudCluster(street, -22, 42, -32, 1.3);
  makeCloudCluster(street, 18, 46, -34, 1.5);
  makeCloudCluster(street, 0, 52, -38, 1.2);

  // === PLACE 2: COZY CAFE INTERIOR (origin x = 120, y = 0, z = 0) ===
  const cafe = new THREE.Group();
  cafe.name = 'cafe';
  cafe.position.set(120, 0, 0);
  scene.add(cafe);

  addBox(cafe, 34, 0.3, 28, mStd({ map: checkerFloorTex('#f3ece0', '#3d4f68', 5, 4) }, 0.45, 0.08), 0, 0.15, 0, false);
  // Warm interior walls + low ceiling (11.5 studs — great for the dog-ate-homework ceiling bonk!)
  const wallIn = mStd({ map: plasterTex('#faecd6', 3, 2) }, 0.78);
  const wainscot = mStd(0x6e4326, 0.7);
  addBox(cafe, 34, 13, 0.8, wallIn, 0, 6.5, -13.5);
  addBox(cafe, 34, 3.6, 1.0, wainscot, 0, 1.8, -13.3);
  addBox(cafe, 0.8, 13, 28, wallIn, -16.5, 6.5, 0);
  addBox(cafe, 0.8, 13, 28, wallIn, 16.5, 6.5, 0);
  // Low ceiling slab (partially open on +Z camera side so camera sees inside clearly!)
  addBox(cafe, 34, 0.8, 22, mStd(0xf4eadb, 0.85), 0, 11.4, -2.8, false);
  // Exposed warm wood ceiling beams
  for (const bx of [-10, 0, 10]) addBox(cafe, 0.8, 0.9, 22, mStd(0x5c361d, 0.75), bx, 10.7, -2.8, false);
  // Cafe menu board
  addBox(cafe, 11.5, 3.8, 0.4, mStd({ map: signTex('CAFE MENU', 'TRUTH LATTE  $4  •  HONEST DONUT  $3', '#1f2937', '#fef08a', '#f59e0b', 640, 220) }, 0.4), 0, 7.6, -12.9);
  // Counter + Espresso machine + Donut display
  addBox(cafe, 16, 3.4, 2.8, mStd(0x5c361d, 0.55), 0, 1.7, -7.2);
  addBox(cafe, 16.6, 0.4, 3.2, mStd(0xf8fafc, 0.25, 0.1), 0, 3.6, -7.2);
  addBox(cafe, 2.2, 2.0, 1.8, mStd(0x9ca3af, 0.25, 0.75), -4.5, 4.8, -7.3);
  addBox(cafe, 3.2, 1.2, 1.8, mStd(0xfef3c7, 0.2), 4.2, 4.4, -7.1);
  // Cozy round tables & red booths
  for (const tx of [-9.5, 9.5]) {
    const cyl = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.1, 0.35, 18), mStd(0x8c5630, 0.5));
    cyl.position.set(tx, 2.6, 2.5);
    cafe.add(cyl);
    addBox(cafe, 0.5, 2.5, 0.5, mStd(0x27272a, 0.5, 0.5), tx, 1.25, 2.5);
    // Red booth seats
    addBox(cafe, 4.0, 1.4, 1.6, mStd(0xb91c1c, 0.58), tx, 0.7, 5.2);
    addBox(cafe, 4.0, 3.2, 0.5, mStd(0x991b1b, 0.58), tx, 1.6, 6.0);
  }
  // Glowing pendant lamps inside Cafe (Shadows = false for speed!)
  for (const lx of [-8, 0, 8]) {
    addBox(cafe, 0.14, 2.2, 0.14, mStd(0x1f2937), lx, 9.4, -2.5, false);
    const bulb = new THREE.Mesh(
      new THREE.SphereGeometry(0.65, 14, 10),
      new THREE.MeshStandardMaterial({ color: 0xfff1c1, emissive: 0xffc864, emissiveIntensity: 1.8 })
    );
    bulb.position.set(lx, 8.2, -2.5);
    cafe.add(bulb);
  }
  const cafeLight = new THREE.PointLight(0xffcf86, 22, 42, 1.2);
  cafeLight.position.set(0, 8.5, 1.5);
  cafe.add(cafeLight);

  // === PLACE 3: TOWN HALL PLAZA & STAGE (origin x = -120, y = 0, z = 0) ===
  const plaza = new THREE.Group();
  plaza.name = 'town_hall';
  plaza.position.set(-120, 0, 0);
  scene.add(plaza);

  addBox(plaza, 160, 0.4, 150, mStd({ map: cobblestoneTex(16, 16) }, 0.85), 0, -0.2, 0, false);
  // Park border grass wings
  addBox(plaza, 50, 0.3, 140, mStd({ map: grassTex(8, 16) }, 0.92), -65, -0.05, 0, false);
  addBox(plaza, 50, 0.3, 140, mStd({ map: grassTex(8, 16) }, 0.92), 65, -0.05, 0, false);

  // Grand Neoclassical Town Hall Facade
  const marble = mStd({ map: plasterTex('#f1ede4', 4, 4) }, 0.65);
  addBox(plaza, 46, 30, 14, marble, 0, 15, -24);
  // Triangle roof pediment approximated as tiered classic Roblox facade
  addBox(plaza, 48, 2.2, 15.5, mStd(0xc9b99c, 0.7), 0, 30.8, -24);
  addBox(plaza, 32, 3.2, 12, mStd(0xdfd4bf, 0.7), 0, 33.4, -24);
  addBox(plaza, 12, 14, 10, marble, 0, 41.0, -24); // Clock tower
  addBox(plaza, 14, 2, 12, mStd(0x334155, 0.6), 0, 48.5, -24);
  // Clock face
  const clockFace = new THREE.Mesh(
    new THREE.CylinderGeometry(3.3, 3.3, 0.5, 28),
    mStd(0xfffbeb, 0.4)
  );
  clockFace.rotation.x = Math.PI / 2;
  clockFace.position.set(0, 41.5, -18.8);
  plaza.add(clockFace);
  addBox(plaza, 0.35, 2.1, 0.25, mStd(0x111827), 0, 42.3, -18.5);
  addBox(plaza, 1.5, 0.35, 0.25, mStd(0x111827), 0.7, 41.5, -18.5);

  // White columns + huge TOWN HALL sign
  for (const cx of [-18, -11, 11, 18]) {
    const col = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.35, 27, 16), mStd(0xfaf8f5, 0.52));
    col.position.set(cx, 13.5, -16.2);
    col.castShadow = true;
    plaza.add(col);
  }
  addBox(plaza, 18, 4.0, 0.6, mStd({ map: signTex('TOWN HALL', 'ANNUAL TRUTH AWARD', '#1e3a8a', '#fde047', '#f8fafc', 640, 180) }, 0.4), 0, 26.8, -16.6);
  // Huge 22-stud arched doors
  addBox(plaza, 11.5, 21.5, 0.6, mStd(0x4c2b17, 0.68), 0, 10.75, -16.8);

  // Elevated red-carpet award stage (surface y = 1.4!)
  addBox(plaza, 26, 1.4, 11, mStd(0x475569, 0.72), 0, 0.7, -8.5);
  addBox(plaza, 24, 0.16, 9.5, mStd(0xb91c1c, 0.75), 0, 1.48, -8.5);
  // Podium
  addBox(plaza, 2.4, 3.3, 1.6, mStd(0x78350f, 0.55), -3.5, 3.05, -5.2);
  // Velvet Trophy Pedestal (right of center so it never blocks Mia's face!)
  addBox(plaza, 1.8, 2.8, 1.8, mStd(0x1f2937, 0.45), 3.4, 2.8, -5.6);

  // Golden Truth Trophy (reusable movable prop — attached to pedestal OR Mia's hand!)
  const trophy = new THREE.Group();
  const goldM = mStd(0xfacc15, 0.18, 0.88);
  addBox(trophy, 1.1, 0.35, 1.1, mStd(0x3f2412, 0.5), 0, 0.17, 0);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.34, 0.9, 14), goldM);
  stem.position.set(0, 0.75, 0);
  trophy.add(stem);
  const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.36, 1.15, 18), goldM);
  cup.position.set(0, 1.55, 0);
  cup.castShadow = true;
  trophy.add(cup);
  // Glowing star halo on trophy
  const star = new THREE.Mesh(
    new THREE.OctahedronGeometry(0.32, 0),
    new THREE.MeshStandardMaterial({ color: 0xfff59d, emissive: 0xfacc15, emissiveIntensity: 1.5 })
  );
  star.position.set(0, 2.45, 0);
  trophy.add(star);
  trophy.position.set(3.4, 4.2, -5.6);
  plaza.add(trophy);

  // Iconic BREAKABLE Town Lamp beside Mayor Greg (snaps when he shoots to 120 FT!)
  const breakLamp = makeLampPost(plaza, 12.2, -6.5, 15.0);
  makeLampPost(plaza, -14.5, -6.5, 15.0);
  makeTree(plaza, -30, -10, 1.25);
  makeTree(plaza, 30, -10, 1.25);
  makeTree(plaza, -36, 8, 1.1);
  makeTree(plaza, 36, 8, 1.1);

  // High layered fluffy clouds for Leo shooting "STRAIGHT PAST THE CLOUDS"!
  const clouds = [];
  clouds.push(makeCloudCluster(plaza, -18, 42, -16, 1.4));
  clouds.push(makeCloudCluster(plaza, 18, 48, -14, 1.5));
  clouds.push(makeCloudCluster(plaza, 0, 56, -12, 1.8));
  clouds.push(makeCloudCluster(plaza, -12, 68, -18, 1.5));
  clouds.push(makeCloudCluster(plaza, 14, 78, -16, 1.6));

  // Spark burst cubes (reused, scaled down to 0 when inactive — NO partial transparency!)
  const sparks = [];
  const sparkMat = new THREE.MeshBasicMaterial({ color: 0xfde047 });
  for (let i = 0; i < 16; i++) {
    const sb = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.6, 0.6), sparkMat);
    sb.scale.setScalar(0.001);
    plaza.add(sb);
    sparks.push(sb);
  }

  return {
    places: { main_street: street, cafe, town_hall: plaza },
    movingCar1,
    movingCar2,
    trophy,
    breakLamp,
    sparks,
    clouds,
  };
}
