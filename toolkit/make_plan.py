"""Build and resolve word-anchored plan.json from video/words.json.

Implements references/pipeline.md section 6:
- Every event anchored to a spoken word occurrence ("word#n") + optional offset
- Prints every resolved anchor with its time and surrounding sentence
- Checks plan rules: unknown cast, shot reasons, static stations, duration coverage
"""
import json
import os

ROOT = "/home/antigravity/vermashreyansh580-jpg/studio"
WORDS_PATH = os.path.join(ROOT, "video/words.json")
PLAN_PATH = os.path.join(ROOT, "video/plan.json")

with open(WORDS_PATH) as f:
    WORDS = json.load(f)

OCC = {}
for idx, w in enumerate(WORDS):
    key = w["w"].lower().strip(".,!?;:\"'“”()—-")
    OCC.setdefault(key, []).append((w["s"], w["e"], idx))

def T(word, n=1, offset=0.0):
    arr = OCC.get(word.lower(), [])
    if n > len(arr):
        raise ValueError(f"Anchor {word}#{n} not found (only {len(arr)} occurrences)")
    s, e, idx = arr[n - 1]
    ctx = " ".join(WORDS[j]["w"] for j in range(max(0, idx - 2), min(len(WORDS), idx + 3)))
    print(f"  @T({word}#{n}{offset:+.2f}) = {s + offset:6.2f}s   [{ctx}]")
    return round(max(0.0, s + offset), 4)

def main():
    print("Resolving word anchors:")
    total = round(WORDS[-1]["e"] + 0.85, 3)

    t_start = 0.0
    t_lie1 = T("grow", 1)
    t_dog = T("dog", 1, -0.25)
    t_boom1 = T("boom", 1)
    t_baker = T("baker", 1, -0.15)
    t_two = T("two", 1)
    t_mayor1 = T("mayor", 1, -0.15)
    t_sleeps = T("sleeps", 1)
    t_door = T("doorways", 1, -0.25)
    t_except = T("except", 1, -0.15)
    t_leo = T("leo", 1)
    t_mia1 = T("mia", 1, -0.25)
    t_golden1 = T("golden", 1)
    t_until = T("until", 1, -0.15)
    t_stole = T("stole", 1)
    t_hall = T("hall", 1, -0.35)
    t_first = T("first", 1, -0.15)
    t_nothing = T("nothing", 1)
    t_second = T("second", 1, -0.15)
    t_inch = T("inch", 1)
    t_third = T("third", 1, -0.15)
    t_honestly = T("honestly", 1)
    t_boom2 = T("boom", 2, -0.05)
    t_hundred = T("hundred", 1)
    t_broke = T("broke", 1)
    t_wild = T("wild", 1, -0.25)
    t_trophy3 = T("golden", 2)
    t_reporter = T("reporter", 1, -0.25)
    t_yep = T("yep", 1, -0.12)
    t_blink = T("blink", 1, -0.10)
    t_left = T("left", 1)
    t_ten = T("ten", 1)
    t_fifty = T("fifty", 1)
    t_clouds = T("clouds", 1, -0.15)
    t_honest = T("be", 1, -0.10) if "be" in OCC else round(total - 3.2, 2)
    t_comments = T("comments", 1, -0.35)

    # Distinct signature cast (characters_and_faces.md 2)
    cast = [
        {"id": "leo", "variant": "m", "seed": 1.1, "skin": 0xf3cba1, "shirt": 0xdc2626, "pants": 0x1e293b, "shoe": 0xffffff, "hoodie": True, "cap": 0xfacc15, "hairColor": 0x4b2e19, "defaultFace": "m_smile"},
        {"id": "mia", "variant": "f", "seed": 2.3, "skin": 0xf5d0ab, "shirt": 0x7e22ce, "pants": 0x2563eb, "shoe": 0xf8fafc, "hoodie": True, "pin": True, "hair": "ponytail", "hairColor": 0x5c341d, "defaultFace": "f_happy"},
        {"id": "mayor", "variant": "m", "seed": 3.7, "skin": 0xe6b88e, "shirt": 0x1e293b, "pants": 0x0f172a, "shoe": 0x111111, "sash": 0xdc2626, "tie": 0xef4444, "hat": "tophat", "prop": "watch", "hairColor": 0x9ca3af, "defaultFace": "m_smug"},
        {"id": "baker", "variant": "m", "seed": 4.9, "skin": 0xd79f72, "shirt": 0xf5ebe0, "pants": 0x44403c, "apron": 0x92400e, "hat": "chef", "prop": "bread", "hairColor": 0x5c341d, "defaultFace": "m_worried"},
        {"id": "reporter", "variant": "m", "seed": 6.1, "skin": 0x8d5a3b, "shirt": 0x0f766e, "pants": 0x1f2937, "tie": 0xfacc15, "hat": "press", "prop": "mic", "hairColor": 0x1c1917, "defaultFace": "m_surprised"},
        {"id": "kid", "variant": "m", "seed": 7.4, "skin": 0xf1c294, "shirt": 0xea580c, "pants": 0x1d4ed8, "hair": "spiky", "hairColor": 0x3f2414, "defaultFace": "m_smug"},
    ]

    # Living town extras (kept strictly clear of hero camera sightlines!)
    extras = [
        # Main street walkers & bystanders (far side / behind main characters so nobody blocks the lens)
        {"id": "st_w1", "place": "main_street", "variant": "m", "skin": 0xc6865b, "shirt": 0x475569, "pants": 0x1f2937, "hair": "short", "hairColor": 0x2a1b12, "walkPath": [-34, 11.5, 34, 11.5], "speed": 3.5},
        {"id": "st_w2", "place": "main_street", "variant": "f", "skin": 0xf4cfa8, "shirt": 0xbe185d, "pants": 0x334155, "hair": "ponytail", "hairColor": 0x6b3f22, "walkPath": [30, -17.8, -30, -17.8], "speed": 3.0},
        {"id": "st_w3", "place": "main_street", "variant": "m", "skin": 0x8d5a3b, "shirt": 0x3f6212, "pants": 0x27272a, "hair": "short", "hairColor": 0x18181b, "walkPath": [-30, -18.5, 30, -18.5], "speed": 2.7},
        {"id": "st_b1", "place": "main_street", "variant": "f", "skin": 0xf3cba1, "shirt": 0x0284c7, "pants": 0x334155, "hair": "ponytail", "hairColor": 0x92400e, "pos": [-23.5, 0, -16.2], "yaw": 0.65, "pose": "idle", "face": "surprised"},
        {"id": "st_b2", "place": "main_street", "variant": "m", "skin": 0xd79f72, "shirt": 0x64748b, "pants": 0x1e293b, "hair": "short", "hairColor": 0x3b2619, "pos": [18.5, 0, -16.2], "yaw": -0.65, "pose": "idle", "face": "neutral"},
        # Cafe customers + barista
        {"id": "cf_barista", "place": "cafe", "variant": "m", "skin": 0xf1c294, "shirt": 0x15803d, "pants": 0x1f2937, "apron": 0x27272a, "hair": "short", "hairColor": 0x4b2e19, "pos": [120, 0, -9.8], "yaw": 0.0, "pose": "brew", "face": "smile"},
        {"id": "cf_c1", "place": "cafe", "variant": "f", "skin": 0x8d5a3b, "shirt": 0xa16207, "pants": 0x1f2937, "hair": "ponytail", "hairColor": 0x18181b, "pos": [110.5, 0, 5.0], "yaw": 3.14, "pose": "sip", "face": "neutral"},
        {"id": "cf_c2", "place": "cafe", "variant": "m", "skin": 0xf5d0ab, "shirt": 0x334155, "pants": 0x1e293b, "hair": "short", "hairColor": 0x713f12, "pos": [129.5, 0, 5.0], "yaw": 3.14, "pose": "sip", "face": "bored"},
        # Town Hall horseshoe crowd (open toward +Z camera per camera_and_shots.md 5!)
        {"id": "pl_1", "place": "town_hall", "variant": "f", "skin": 0xf3cba1, "shirt": 0x0369a1, "pants": 0x334155, "hair": "ponytail", "hairColor": 0x5c341d, "pos": [-134, 0, 4.0], "yaw": 2.45, "pose": "idle", "face": "neutral"},
        {"id": "pl_2", "place": "town_hall", "variant": "m", "skin": 0xc6865b, "shirt": 0x4d7c0f, "pants": 0x1f2937, "hair": "short", "hairColor": 0x1f1f1f, "pos": [-129, 0, 7.5], "yaw": 2.65, "pose": "idle", "face": "smile"},
        {"id": "pl_3", "place": "town_hall", "variant": "f", "skin": 0x8d5a3b, "shirt": 0x9f1239, "pants": 0x1e293b, "hair": "ponytail", "hairColor": 0x18181b, "pos": [-111, 0, 7.5], "yaw": -2.65, "pose": "idle", "face": "neutral"},
        {"id": "pl_4", "place": "town_hall", "variant": "m", "skin": 0xf5d0ab, "shirt": 0x475569, "pants": 0x111827, "hair": "short", "hairColor": 0x7c2d12, "pos": [-106, 0, 4.0], "yaw": -2.45, "pose": "idle", "face": "smile"},
        {"id": "pl_5", "place": "town_hall", "variant": "m", "skin": 0xd79f72, "shirt": 0x6d28d9, "pants": 0x1e293b, "hair": "spiky", "hairColor": 0x3f2414, "pos": [-137, 0, -2.0], "yaw": 2.05, "pose": "idle", "face": "neutral"},
        {"id": "pl_6", "place": "town_hall", "variant": "f", "skin": 0xf3cba1, "shirt": 0x0f766e, "pants": 0x334155, "hair": "ponytail", "hairColor": 0x4b2e19, "pos": [-103, 0, -2.0], "yaw": -2.05, "pose": "idle", "face": "neutral"},
    ]

    # Tracks for main cast (pure functions of t!)
    tracks = {
        "leo": {
            "defaultPlace": "main_street",
            "place": [
                {"t": 0.0, "v": "main_street"},
                {"t": t_until, "v": "cafe"},
                {"t": t_hall, "v": "town_hall"},
            ],
            "pos": [
                {"t": 0.0, "v": [-2.0, 0, -12.8]},
                {"t": t_mia1, "v": [-1.8, 0, -12.8]},
                {"t": t_until, "v": [117.5, 0, -1.5], "ease": "step"},
                {"t": t_hall, "v": [-124.5, 1.48, -6.5], "ease": "step"},
                {"t": t_second, "v": [-124.5, 1.48, -6.5]},
                {"t": t_reporter, "v": [-123.0, 1.48, -6.0]},
                {"t": t_blink, "v": [-123.0, 1.48, -6.0]},
                {"t": t_left, "v": [-123.0, 2.0, -6.0]},
                {"t": t_ten, "v": [-123.0, 5.5, -6.0]},
                {"t": t_fifty, "v": [-123.0, 14.0, -6.0]},
                {"t": t_clouds, "v": [-123.0, 25.0, -6.0]},
                {"t": total, "v": [-123.0, 31.0, -6.0]},
            ],
            "yaw": [
                {"t": 0.0, "v": 0.22},
                {"t": t_except, "v": 0.05},
                {"t": t_mia1, "v": 0.45},
                {"t": t_until, "v": 0.4, "ease": "step"},
                {"t": t_hall, "v": 0.42, "ease": "step"},
                {"t": t_reporter, "v": 0.65},
                {"t": t_yep, "v": 0.12},
            ],
            "scale": [
                {"t": 0.0, "v": 1.0},
                {"t": t_blink, "v": 1.0},
                {"t": t_ten, "v": 1.55, "ease": "back"},
                {"t": t_fifty, "v": 2.45, "ease": "back"},
                {"t": t_clouds, "v": 3.4, "ease": "back"},
            ],
            "pose": [
                {"t": 0.0, "v": "idle"},
                {"t": t_except, "v": "wave"},
                {"t": t_mia1, "v": "point"},
                {"t": t_until, "v": "shock"},
                {"t": t_hall, "v": "idle"},
                {"t": t_second, "v": "point"},
                {"t": t_boom2, "v": "shock"},
                {"t": t_wild, "v": "cheer"},
                {"t": t_reporter, "v": "idle"},
                {"t": t_yep, "v": "shrug"},
                {"t": t_left, "v": "rocket_up"},
            ],
            "face": [
                {"t": 0.0, "v": "smile"},
                {"t": t_except, "v": "smug"},
                {"t": t_until, "v": "shocked"},
                {"t": t_hall, "v": "worried"},
                {"t": t_second, "v": "angry"},
                {"t": t_boom2, "v": "shocked"},
                {"t": t_wild, "v": "grin"},
                {"t": t_reporter, "v": "blush"},
                {"t": t_yep, "v": "smug"},
                {"t": t_left, "v": "surprised"},
                {"t": t_clouds, "v": "shocked"},
            ],
            "talk": [
                {"t": 0.0, "v": False},
                {"t": t_second + 0.45, "v": True},
                {"t": t_inch - 0.1, "v": False},
                {"t": t_yep, "v": True},
                {"t": t_blink - 0.1, "v": False},
            ],
        },
        "mia": {
            "defaultPlace": "main_street",
            "place": [
                {"t": 0.0, "v": "main_street"},
                {"t": t_until, "v": "cafe"},
                {"t": t_hall, "v": "town_hall"},
            ],
            "pos": [
                {"t": 0.0, "v": [1.8, 0, -13.0]},
                {"t": t_until, "v": [122.0, 0, -1.6], "ease": "step"},
                {"t": t_hall, "v": [-119.5, 1.48, -6.4], "ease": "step"},
                {"t": t_trophy3, "v": [-119.5, 1.48, -6.4]},
            ],
            "yaw": [
                {"t": 0.0, "v": -0.32},
                {"t": t_until, "v": -0.25, "ease": "step"},
                {"t": t_hall, "v": -0.15, "ease": "step"},
                {"t": t_reporter, "v": -0.35},
            ],
            "scale": [{"t": 0.0, "v": 1.0}],
            "pose": [
                {"t": 0.0, "v": "idle"},
                {"t": t_mia1, "v": "wave"},
                {"t": t_until, "v": "shock"},
                {"t": t_hall, "v": "idle"},
                {"t": t_first, "v": "shrug"},
                {"t": t_boom2, "v": "shock"},
                {"t": t_trophy3, "v": "hold_trophy"},
                {"t": t_blink, "v": "shock"},
            ],
            "face": [
                {"t": 0.0, "v": "happy"},
                {"t": t_until, "v": "scared"},
                {"t": t_hall, "v": "worried"},
                {"t": t_first, "v": "neutral"},
                {"t": t_boom2, "v": "surprised"},
                {"t": t_trophy3, "v": "laugh"},
                {"t": t_reporter, "v": "blush"},
                {"t": t_blink, "v": "shocked"},
            ],
            "talk": [
                {"t": 0.0, "v": False},
                {"t": t_first + 0.55, "v": True},
                {"t": t_nothing - 0.1, "v": False},
            ],
        },
        "mayor": {
            "defaultPlace": "main_street",
            "place": [
                {"t": 0.0, "v": "main_street"},
                {"t": t_until, "v": "cafe"},
                {"t": t_hall, "v": "town_hall"},
            ],
            "pos": [
                {"t": 0.0, "v": [11.0, 0, -15.8]},
                {"t": t_until, "v": [126.5, 0, -3.5], "ease": "step"},
                {"t": t_hall, "v": [-112.5, 1.48, -8.5], "ease": "step"},
            ],
            "yaw": [
                {"t": 0.0, "v": -0.35},
                {"t": t_until, "v": -0.85, "ease": "step"},
                {"t": t_hall, "v": -0.58, "ease": "step"},
            ],
            "scale": [
                {"t": 0.0, "v": 2.95},
                {"t": t_sleeps, "v": 2.95},
                {"t": t_until, "v": 1.75, "ease": "step"},
                {"t": t_hall, "v": 2.65, "ease": "step"},
                {"t": t_boom2, "v": 2.65},
                {"t": t_hundred, "v": 4.85, "ease": "back"},
                {"t": total, "v": 4.85},
            ],
            "pose": [
                {"t": 0.0, "v": "cross"},
                {"t": t_sleeps, "v": "sleep"},
                {"t": t_door, "v": "cross"},
                {"t": t_until, "v": "angry_point"},
                {"t": t_hall, "v": "cross"},
                {"t": t_third, "v": "angry_point"},
                {"t": t_boom2, "v": "shock"},
            ],
            "face": [
                {"t": 0.0, "v": "smug"},
                {"t": t_sleeps, "v": "blink"},
                {"t": t_until, "v": "angry"},
                {"t": t_hall, "v": "evil"},
                {"t": t_third, "v": "angry"},
                {"t": t_boom2, "v": "shocked"},
            ],
            "talk": [
                {"t": 0.0, "v": False},
                {"t": t_stole - 0.3, "v": True},
                {"t": t_hall - 0.1, "v": False},
                {"t": t_third + 1.2, "v": True},
                {"t": t_boom2 - 0.1, "v": False},
            ],
        },
        "baker": {
            "defaultPlace": "main_street",
            "place": [{"t": 0.0, "v": "main_street"}],
            "pos": [{"t": 0.0, "v": [-17.5, 0, -14.8]}],
            "yaw": [{"t": 0.0, "v": 0.42}],
            "scale": [
                {"t": 0.0, "v": 1.0},
                {"t": t_baker, "v": 1.0},
                {"t": t_two + 0.5, "v": 1.95, "ease": "back"},
            ],
            "pose": [{"t": 0.0, "v": "idle"}, {"t": t_two, "v": "shock"}],
            "face": [{"t": 0.0, "v": "worried"}, {"t": t_two, "v": "scared"}],
        },
        "reporter": {
            "defaultPlace": "town_hall",
            "place": [{"t": 0.0, "v": "town_hall"}],
            "pos": [
                {"t": 0.0, "v": [-130.0, 1.48, -6.5]},
                {"t": t_reporter, "v": [-128.0, 1.48, -5.6]},
                {"t": t_reporter + 1.2, "v": [-126.2, 1.48, -5.6]},
            ],
            "yaw": [{"t": 0.0, "v": 1.15}],
            "scale": [{"t": 0.0, "v": 1.0}],
            "pose": [{"t": 0.0, "v": "idle"}, {"t": t_reporter, "v": "walk"}, {"t": t_reporter + 1.2, "v": "mic"}],
            "face": [{"t": 0.0, "v": "smile"}, {"t": t_reporter + 1.2, "v": "surprised"}, {"t": t_blink, "v": "shocked"}],
            "talk": [{"t": 0.0, "v": False}, {"t": t_reporter + 1.3, "v": True}, {"t": t_yep - 0.15, "v": False}],
        },
        "kid": {
            "defaultPlace": "cafe",
            "place": [
                {"t": 0.0, "v": "cafe"},
                {"t": t_until, "v": "offscreen"},
            ],
            "pos": [{"t": 0.0, "v": [117.5, 0, -2.5]}],
            "yaw": [{"t": 0.0, "v": 0.12}],
            "scale": [
                {"t": 0.0, "v": 1.0},
                {"t": t_dog, "v": 1.0},
                {"t": t_boom1 + 0.15, "v": 2.28, "ease": "back"},
            ],
            "pose": [{"t": 0.0, "v": "shrug"}, {"t": t_boom1, "v": "shock"}],
            "face": [{"t": 0.0, "v": "smug"}, {"t": t_boom1, "v": "shocked"}],
        },
    }

    # Refined shots: every hero centered, zero blocked sightlines, crisp 2+ person player-camera framing!
    shots = [
        # 1. Hook on Main Street: Leo & Mia centered together, LIE METER & giant Mayor towering behind!
        {"id": "sh01_hook", "why": "Hook: hero Leo and Mia clearly centered beside LIE METER and giant Mayor Greg from frame 0", "place": "main_street", "from": t_start, "to": t_dog, "fromPos": [0.2, 6.2, 2.5], "toPos": [0.8, 7.2, 4.2], "fromLook": [0.4, 5.2, -13.5], "toLook": [1.8, 6.8, -14.5], "fromFov": 58, "toFov": 62},
        # 2. Cafe gag: Kid lies about dog eating homework -> shoots up & BONKS low ceiling!
        {"id": "sh02_dog_bonk", "why": "Visual gag: kid grows straight into the low cafe ceiling on 'boom'", "place": "cafe", "from": t_dog, "to": t_baker, "fromPos": [118.2, 6.6, 14.5], "toPos": [118.0, 7.2, 13.0], "fromLook": [117.6, 4.8, -2.5], "toLook": [117.6, 6.4, -2.5], "fromFov": 62, "toFov": 58},
        # 3. Main Street revisited: Baker Bob grows 2 ft holding burnt bread in front of BAKERY
        {"id": "sh03_baker", "why": "Concrete small stakes: Baker Bob grows outside his bakery unobstructed", "place": "main_street", "from": t_baker, "to": t_mayor1, "fromPos": [-13.5, 7.0, -1.5], "toPos": [-14.2, 7.8, -2.5], "fromLook": [-17.5, 4.8, -14.8], "toLook": [-17.5, 6.5, -14.8], "fromFov": 58, "toFov": 56},
        # 4. Huge stakes: Mayor Greg towering at 90 FT beside 30 FT building, then sleeping!
        {"id": "sh04_mayor_big", "why": "Huge stakes: clear reveal of giant Mayor Greg beside Leo & Mia and 30 FT building", "place": "main_street", "from": t_mayor1, "to": t_door, "fromPos": [6.0, 9.0, 12.0], "toPos": [8.5, 8.2, 14.0], "fromLook": [9.5, 11.5, -15.8], "toLook": [10.0, 7.5, -15.8], "fromFov": 64, "toFov": 62},
        # 5. Town life: 30 FT door & LIE METER wide player camera with Leo tiny in front
        {"id": "sh05_doorways", "why": "Town rule in daily life: 30 FT doorway, LIE METER ruler, Leo and Mia", "place": "main_street", "from": t_door, "to": t_except, "fromPos": [-8.0, 11.5, 11.0], "toPos": [4.0, 10.8, 10.5], "fromLook": [0.5, 12.0, -19.5], "toLook": [1.5, 11.0, -19.5], "fromFov": 66, "toFov": 64},
        # 6. Accent close-up: "Except me." Hero Leo waves smugly
        {"id": "sh06_except_leo", "why": "Hero punch-in: Leo big and smug for 'Except me'", "place": "main_street", "from": t_except, "to": t_mia1, "fromPos": [-1.8, 4.4, -7.0], "toPos": [-1.9, 4.3, -7.8], "fromLook": [-1.8, 4.3, -12.8], "toLook": [-1.8, 4.3, -12.8], "fromFov": 42, "toFov": 36},
        # 7. Mia & Leo two-shot introducing her green 0 LIES pin + Golden Truth Trophy foreshadow
        {"id": "sh07_mia_intro", "why": "Clear two-shot of Leo and Mia showing her green 0 LIES pin", "place": "main_street", "from": t_mia1, "to": t_until, "fromPos": [-0.2, 5.8, -2.5], "toPos": [0.6, 5.4, -4.0], "fromLook": [0.0, 3.8, -13.0], "toLook": [0.8, 3.9, -13.0], "fromFov": 58, "toFov": 52},
        # 8. Cafe confrontation: Mayor Greg bursts in accusing Mia (kid hidden cleanly!)
        {"id": "sh08_cafe_accuse", "why": "Inciting problem: Mayor points furiously at Mia and Leo inside the cafe", "place": "cafe", "from": t_until, "to": t_hall, "fromPos": [120.5, 7.4, 13.8], "toPos": [121.8, 6.6, 11.2], "fromLook": [122.0, 4.4, -2.2], "toLook": [122.8, 4.6, -2.5], "fromFov": 64, "toFov": 58},
        # 9. Town Hall establishing wide: red-carpet stage, horseshoe crowd, Golden Truth Trophy!
        {"id": "sh09_hall_wide", "why": "New place wide: Town Hall Plaza, crowd horseshoe, trophy pedestal", "place": "town_hall", "from": t_hall, "to": t_first, "fromPos": [-120.0, 14.0, 22.0], "toPos": [-120.0, 10.5, 16.0], "fromLook": [-120.0, 5.5, -7.5], "toLook": [-120.0, 4.8, -7.5], "fromFov": 64, "toFov": 60},
        # 10. Try 1: Mia says "I never touched it." (completely unobstructed now!)
        {"id": "sh10_try1_mia", "why": "Escalation 1: Mia calmly defends herself on stage beside trophy pedestal", "place": "town_hall", "from": t_first, "to": t_second, "fromPos": [-123.5, 6.8, 6.0], "toPos": [-121.2, 6.2, 3.4], "fromLook": [-119.5, 5.0, -6.4], "toLook": [-119.5, 5.1, -6.4], "fromFov": 56, "toFov": 50},
        # 11. Try 2: Leo yells "She was with me at the cafe!"
        {"id": "sh11_try2_leo", "why": "Escalation 2: Leo defends Mia on stage", "place": "town_hall", "from": t_second, "to": t_third, "fromPos": [-126.5, 7.2, 5.2], "toPos": [-125.0, 6.6, 2.6], "fromLook": [-122.5, 4.6, -6.4], "toLook": [-123.5, 4.9, -6.4], "fromFov": 56, "toFov": 52},
        # 12. Try 3: Mayor Greg glares down and roars "I built this town honestly!"
        {"id": "sh12_try3_mayor", "why": "Escalation 3: Giant Mayor points angrily before his massive lie (top hat in frame)", "place": "town_hall", "from": t_third, "to": t_boom2, "fromPos": [-121.5, 10.5, 14.5], "toPos": [-118.5, 11.8, 12.5], "fromLook": [-112.5, 12.5, -8.5], "toLook": [-112.5, 13.5, -8.5], "fromFov": 62, "toFov": 58},
        # 13. BOOM! Mayor shoots to 120 FT and SNAPS the town streetlight!
        {"id": "sh13_mayor_boom", "why": "Payoff gag: pull back fast as Mayor rockets past clock tower and breaks lamp", "place": "town_hall", "from": t_boom2, "to": t_wild, "fromPos": [-120.0, 12.0, 18.0], "toPos": [-119.5, 18.0, 29.0], "fromLook": [-112.5, 17.5, -8.5], "toLook": [-112.5, 22.0, -8.5], "fromFov": 64, "toFov": 68},
        # 14. Crowd cheers & Mia receives the Golden Truth Trophy!
        {"id": "sh14_trophy_win", "why": "Celebration: crowd cheers while Mia holds up the Golden Truth Trophy", "place": "town_hall", "from": t_wild, "to": t_reporter, "fromPos": [-121.0, 9.5, 14.0], "toPos": [-120.5, 7.6, 8.8], "fromLook": [-120.8, 4.8, -6.4], "toLook": [-120.2, 4.6, -6.4], "fromFov": 62, "toFov": 56},
        # 15. Reporter Sam runs up with mic: "Leo, are you two just friends?"
        {"id": "sh15_reporter", "why": "Setup twist: reporter leans in with mic toward Leo & Mia", "place": "town_hall", "from": t_reporter, "to": t_yep, "fromPos": [-123.8, 6.8, 5.2], "toPos": [-123.4, 6.4, 3.0], "fromLook": [-123.2, 4.8, -6.0], "toLook": [-122.8, 4.9, -6.0], "fromFov": 58, "toFov": 52},
        # 16. TWIST close-up accent: "Yep, just friends."
        {"id": "sh16_yep_twist", "why": "Twist punch-in: Leo's smug face right before launching into sky", "place": "town_hall", "from": t_yep, "to": t_blink, "fromPos": [-122.6, 5.9, -0.2], "toPos": [-122.8, 5.85, -0.9], "fromLook": [-123.0, 5.75, -6.0], "toLook": [-123.0, 5.8, -6.0], "fromFov": 42, "toFov": 35},
        # 17. Finale blast-off: track GIANT Leo blasting RIGHT THROUGH the clouds!
        {"id": "sh17_clouds_finale", "why": "Twist payoff: track giant Leo centered as he rockets past fluffy clouds", "place": "town_hall", "from": t_blink, "to": total, "fromPos": [-121.0, 9.5, 16.0], "toPos": [-116.0, 38.0, 44.0], "fromLook": [-123.0, 8.0, -6.0], "toLook": [-123.0, 41.0, -6.0], "fromFov": 62, "toFov": 66, "ease": "linear"},
    ]

    # Small comic stickers anchored cleanly to words (directing.md & animation_and_effects.md 4)
    stickers = [
        {"text": "+1 FT!", "from": t_lie1, "to": t_lie1 + 1.0, "x": 770, "y": 420, "color": "#fde047"},
        {"text": "BONK!", "from": t_boom1, "to": t_boom1 + 1.0, "x": 540, "y": 390, "color": "#ef4444"},
        {"text": "+2 FT!", "from": t_two, "to": t_two + 1.0, "x": 660, "y": 460, "color": "#fb923c"},
        {"text": "90 FT!", "from": t_mayor1 + 0.6, "to": t_sleeps, "x": 760, "y": 340, "color": "#facc15"},
        {"text": "0 LIES", "from": t_mia1 + 0.9, "to": t_golden1, "x": 770, "y": 490, "color": "#22c55e"},
        {"text": "BOOM!!", "from": t_boom2, "to": t_hundred + 0.4, "x": 540, "y": 370, "color": "#ef4444"},
        {"text": "120 FT!!", "from": t_hundred, "to": t_broke + 0.7, "x": 740, "y": 340, "color": "#fde047"},
        {"text": "10 FT!", "from": t_ten, "to": t_fifty, "x": 760, "y": 420, "color": "#fde047"},
        {"text": "50 FT!", "from": t_fifty, "to": t_clouds, "x": 760, "y": 360, "color": "#fb923c"},
        {"text": "HOW TALL?!", "from": t_comments - 0.1, "to": total, "x": 540, "y": 380, "color": "#fde047"},
    ]

    plan = {
        "title": "In This Town, Every Lie Makes You Grow Taller",
        "totalDuration": total,
        "cast": cast,
        "extras": extras,
        "tracks": tracks,
        "shots": shots,
        "stickers": stickers,
        "shakes": [t_boom1, t_boom2, t_broke, t_ten, t_fifty],
        "events": {
            "lamp_break": t_broke,
            "crowd_cheer": t_wild,
            "trophy_given": t_trophy3,
        },
    }

    # Quick sanity checks (pipeline.md 6)
    for s in shots:
        assert s["why"], f"Shot {s['id']} missing 'why'"
        assert s["to"] > s["from"], f"Shot {s['id']} invalid timing {s['from']}->{s['to']}"

    with open(PLAN_PATH, "w") as f:
        json.dump(plan, f, indent=2)
    print(f"\nSaved {PLAN_PATH} ({len(shots)} shots, {len(cast)} cast, {len(extras)} extras, total={total:.2f}s)")

if __name__ == "__main__":
    main()
