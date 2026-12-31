#!/usr/bin/env python3
"""Builds projects/three-dates/story.json for "Three Dates Or Else" (script as given by the user, unchanged).

Run from the repository root:  python projects/three-dates/make_story.py
Word cues are found by phrase from script.txt, so the cues stay right if the script changes.

Look rules (user approved, round 7+):
  - vertical 9:16, 720 x 1280 frames.
  - strong warm sun from one side, clear soft shadows, cooler fill, rim light on characters, deeper contrast.
  - night: blue moonlight with warm lamp pools.
  - a new camera angle and action every 1.5-2.0 s; Noah is not centred in front of the law sign.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = (HERE / "script.txt").read_text(encoding="utf-8")


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("\u2019", "'"))


WORDS = [norm(w) for w in SCRIPT.split() if norm(w)]


def W(*phrase, nth=0):
    """Index of the nth occurrence of the phrase's first word in the script (word 0 = the first spoken word)."""
    p = [norm(x) for x in phrase]
    found = 0
    for i in range(len(WORDS) - len(p) + 1):
        if WORDS[i:i + len(p)] == p:
            if found == nth:
                return i
            found += 1
    raise SystemExit("phrase not in script.txt: " + " ".join(phrase))


# ---------------------------------------------------------------- looks (bright, no ambient occlusion anywhere)
def look(sky, fog, hemi, key, post, rim=None):
    d = {"sky": sky, "fog": fog, "lights": {"hemi": hemi, "key": key}, "post": post}
    if rim is not None:
        d["lights"]["rim"] = rim
    return d


# round 7 look: deeper contrast than the first cut, stronger key, cooler fill
DAY_BRIGHT = look(
    {"top": "#6fb8f2", "horizon": "#d2ebff", "gradientHeight": 0.5, "haze": "#e8f5ff", "hazeHeight": 0.05,
     "cloudLight": "#ffffff", "cloudDark": "#cadcee", "cloudCover": 0.45, "cloudScale": 1.15, "cloudSeed": 3},
    {"color": "#cfe2f4", "density": 0.0026},
    {"sky": "#b4d2ff", "ground": "#8a8794", "intensity": 1.05},                                    # cool fill
    {"color": "#ffd7a2", "intensity": 3.5, "from": [-0.92, 0.52, 0.30], "shadow": True},           # strong warm sun from the left
    {"toneMapping": "none", "exposure": 0.98, "bloom": {"strength": 0.22, "radius": 0.6, "threshold": 0.95},
     "grade": {"saturation": 1.20, "contrast": 1.14, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.93], "gamma": 1, "vignette": 0}},
    rim={"color": "#d6e6ff", "intensity": 2.0, "from": [0.86, 0.38, -0.78]},                       # cool rim from behind
)

PARK_MORNING = look(
    {"top": "#7ac6f2", "horizon": "#e4f4e6", "gradientHeight": 0.5, "haze": "#f0f8e8", "hazeHeight": 0.05,
     "cloudLight": "#ffffff", "cloudDark": "#cfe2d4", "cloudCover": 0.45, "cloudScale": 1.15, "cloudSeed": 8},
    {"color": "#d6e8d8", "density": 0.0026},
    {"sky": "#b8d6ff", "ground": "#98a08c", "intensity": 1.1},
    {"color": "#ffd9a8", "intensity": 3.3, "from": [0.9, 0.5, 0.32], "shadow": True},              # warm sun from the right
    {"toneMapping": "none", "exposure": 0.99, "bloom": {"strength": 0.22, "radius": 0.6, "threshold": 0.95},
     "grade": {"saturation": 1.2, "contrast": 1.13, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.93], "gamma": 1, "vignette": 0}},
    rim={"color": "#d0e4ff", "intensity": 2.0, "from": [-0.84, 0.4, -0.8]},
)

PARK_NIGHT = look(
    {"top": "#0b1330", "horizon": "#243a7a", "gradientHeight": 0.5, "haze": "#2e4488", "hazeHeight": 0.04,
     "cloudLight": "#3e5296", "cloudDark": "#10183a", "cloudCover": 0.3, "cloudScale": 1.2, "cloudSeed": 5},
    {"color": "#18244e", "density": 0.0026},
    {"sky": "#3f5ec4", "ground": "#0b1020", "intensity": 0.68},                                    # blue night fill
    {"color": "#84b0ff", "intensity": 2.3, "from": [-0.58, 0.7, 0.48], "shadow": True},            # blue moonlight
    {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.2, "radius": 0.8, "threshold": 0.95},
     "grade": {"saturation": 1.18, "contrast": 1.12, "lift": [0.0, 0.004, 0.02], "gain": [0.97, 1.01, 1.12], "gamma": 1, "vignette": 0}},
    rim={"color": "#c2d8ff", "intensity": 1.3, "from": [0.62, 0.35, -0.8]},                        # moonlit rim; warm lamp pools come from the set's point lights
)

SQUARE_NIGHT = look(
    {"top": "#141c44", "horizon": "#3a3f8a", "gradientHeight": 0.5, "haze": "#5a52a0", "hazeHeight": 0.04,
     "cloudLight": "#5a62ac", "cloudDark": "#181f48", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 6},
    {"color": "#262c5a", "density": 0.0026},
    {"sky": "#5a74c8", "ground": "#1a1a2e", "intensity": 0.85},
    {"color": "#a4c2ff", "intensity": 2.0, "from": [0.45, 0.68, 0.55], "shadow": True},
    {"toneMapping": "none", "exposure": 1.1, "bloom": {"strength": 0.28, "radius": 0.7, "threshold": 0.94},
     "grade": {"saturation": 1.16, "contrast": 1.1, "lift": [0.0, 0.004, 0.02], "gain": [1.0, 1.02, 1.1], "gamma": 1, "vignette": 0}},
    rim={"color": "#c6daff", "intensity": 1.5, "from": [-0.7, 0.35, -0.7]},
)

OFFICE = look(
    {"top": "#e8dcc0", "horizon": "#f2e6c8", "gradientHeight": 0.5, "haze": "#f2e6c8", "hazeHeight": 0.03,
     "cloudLight": "#fff6e0", "cloudDark": "#e8dcc0", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 2},
    {"color": "#d8c8a8", "density": 0.0004},
    {"sky": "#9db6e6", "ground": "#5a4a40", "intensity": 0.8},
    {"color": "#ffd6a2", "intensity": 3.1, "from": [-0.9, 0.52, 0.30], "shadow": True},
    {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.3, "radius": 0.7, "threshold": 0.93},
     "grade": {"saturation": 1.14, "contrast": 1.12, "lift": [0.004, 0.003, 0], "gain": [1.05, 1.0, 0.93], "gamma": 1, "vignette": 0}},
    rim={"color": "#bcd4ff", "intensity": 1.7, "from": [0.78, 0.36, -0.8]},
)

OFFICE_DAY = look(
    OFFICE["sky"], {"color": "#e0d0b0", "density": 0.0003},
    {"sky": "#b0cdfa", "ground": "#7a5a40", "intensity": 0.95},
    {"color": "#ffe0b2", "intensity": 3.3, "from": [-0.85, 0.56, 0.32], "shadow": True},
    {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.26, "radius": 0.6, "threshold": 0.94},
     "grade": {"saturation": 1.16, "contrast": 1.12, "lift": [0, 0, 0], "gain": [1.05, 1.0, 0.93], "gamma": 1, "vignette": 0}},
    rim={"color": "#d0e4ff", "intensity": 1.9, "from": [0.8, 0.35, -0.8]},
)

OFFICE_TV = look(
    OFFICE["sky"], {"color": "#4e5278", "density": 0.0006},
    {"sky": "#7f8cc4", "ground": "#3a2c3c", "intensity": 0.85},
    {"color": "#cfdcff", "intensity": 1.4, "from": [0.2, 0.7, 0.8], "shadow": True},
    {"toneMapping": "none", "exposure": 1.12, "bloom": {"strength": 0.3, "radius": 0.7, "threshold": 0.93},
     "grade": {"saturation": 1.16, "contrast": 1.1, "lift": [0.004, 0.006, 0.02], "gain": [0.98, 1.0, 1.1], "gamma": 1, "vignette": 0}},
    rim={"color": "#a8c4ff", "intensity": 1.3, "from": [-0.6, 0.4, -0.8]},
)

SC = {
    "sq_day": dict(set="townSquare", look="DAY_SUN", lookOverrides=DAY_BRIGHT, setParams={"lit": 0.15}, shadow={"focus": [0, 0, -5], "extent": 40}),
    "sq_evening": dict(set="townSquare", look="DUSK_MAGENTA", lookOverrides=SQUARE_NIGHT, setParams={"lit": 0.85}, shadow={"focus": [0, 0, -6], "extent": 46}),
    "sq_crash": dict(set="townSquare", look="DUSK_MAGENTA", lookOverrides=SQUARE_NIGHT, setParams={"lit": 0.85, "sign": False}, shadow={"focus": [-2, 0, -6], "extent": 40}),
    "park_night": dict(set="park", look="NIGHT_EMBER", lookOverrides=PARK_NIGHT, setParams={"lamps": True}, shadow={"focus": [-3, 0, -3], "extent": 32}),
    "park_morning": dict(set="park", look="DAY_SUN", lookOverrides=PARK_MORNING, setParams={"lamps": False}, shadow={"focus": [-3, 0, -3], "extent": 32}),
    "office": dict(set="mayorsOffice", look="INTERIOR_NEUTRAL", lookOverrides=OFFICE, shadow={"focus": [0, 2, -4], "extent": 24}),
    "office_tv": dict(set="mayorsOffice", look="INTERIOR_NEUTRAL", lookOverrides=OFFICE_TV, shadow={"focus": [0, 2, -4], "extent": 24}),
    "office_day": dict(set="mayorsOffice", look="PEACH_HIGHKEY", lookOverrides=OFFICE_DAY, shadow={"focus": [0, 2, -4], "extent": 24}),
}


def shot(id, cue, scene, actors, camera, **extra):
    s = {"id": id, "cue": cue}
    s.update(SC[scene] if isinstance(scene, str) else scene)
    s["actors"] = actors
    s["camera"] = camera
    s.update(extra)
    return s


def actor(character, x, z, yaw=None, faces=None, clips=None, talk=None, **kw):
    a = {"character": character, "pos": [x, z]}
    if yaw is not None:
        a["yaw"] = yaw
    if faces is not None:
        a["faces"] = faces
    if clips is not None:
        a["clips"] = clips
    if talk is not None:
        a["talk"] = talk
    a.update(kw)
    return a


def face(f, v):
    return {"f": f, "v": v}


def wface(word, v):
    return {"word": word, "v": v}


def clip(name, word):
    return {"clip": name, "word": word}


def held(name):
    return {"clip": name, "at": -100}


def toward(p, t, k):
    return [round(p[i] + (t[i] - p[i]) * k, 2) for i in range(3)]


def push(pos0, pos1, target, fov=56, ease="linear"):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos0, "target": target},
                                 {"u": 1, "pos": pos1, "target": target, "ease": ease}]}


def med(x, z, side=3.2, dist=11.6, h=4.5, ty=3.9, pushf=0.14, fov=56):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def close(x, z, side=1.4, dist=7.8, h=5.0, ty=4.3, pushf=0.06, fov=56):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def wide(x, z, side=6.0, dist=22.0, h=7.5, ty=4.6, pushf=0.12, fov=60):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def whip(pos, target, side, to_pos=None, fov=56, pan=2):
    """a whip-in: the camera starts `side` studs off the target and lands within a few frames."""
    keys = [{"f": -1, "pos": pos, "target": [target[0] + side, target[1], target[2]]},
            {"f": pan, "pos": pos, "target": target, "ease": "easeOutCubic"},
            {"u": 1, "pos": to_pos or pos, "target": target, "ease": "linear"}]
    return {"fov": fov, "keys": keys}


def tilt(pos, target, target2, fov=56):
    """a tilt or rise: the camera stays and looks from one target to another."""
    return {"fov": fov, "keys": [{"u": 0, "pos": pos, "target": target},
                                 {"u": 1, "pos": pos, "target": target2, "ease": "easeInOutSine"}]}


def props(*items):
    return {"type": "props", "items": [dict(i) for i in items]}


def crowd(palette, count, area, facing=0, **kw):
    c = {"palette": palette, "count": count, "area": area, "facing": facing}
    c.update(kw)
    return c


WALKERS = lambda: [crowd("water", 10, [-12, -17, 12, -10], facing=0, mood="calm", walk=0.5, walkDir=0, bothWays=True, speed=0.16),
                   crowd("fire", 8, [-13, -24, 13, -18], facing=0, mood="calm", walk=0.4, walkDir=0, bothWays=True, speed=0.14)]

CROWD10 = ["crowd_jax", "crowd_dex", "crowd_mia", "crowd_kai", "crowd_zoe", "crowd_tess", "crowd_theo", "crowd_holly", "crowd_milo", "crowd_rosa"]
shots = []

# ================================================================ A. THE LAW (day town square) — new angle + action each shot
t = W("In", "this")
shots.append(shot("01_town", t, "sq_day", [
    actor("hero", -2.6, -4.6, yaw=14, talk=[t, W("eighteen")], faces=[face(0, "neutralTalk"), wface(W("three"), "bigHappy")],
          clips=[held("walk"), clip("handUpQuick", W("three"))], to=[-1.8, -0.4]),
], push([4.8, 7.6, 15.5], [4.0, 7.0, 13.4], [0.6, 5.4, -7.5], fov=56), crowds=WALKERS(),
   sfx=[{"type": "kit_bird_0", "at": 0, "gain": -11}, {"type": "kit_step_concrete_0", "at": 0, "gain": -8}, {"type": "pop_soft_in", "at": 0}]))

t = W("government")
shots.append(shot("02_law_sign", t, "sq_day", [
    actor("hero", 3.0, -1.6, yaw=-34, talk=[t, W("eighteen")], faces=[face(0, "neutralTalk"), wface(W("eighteen"), "worried")],
          clips=[held("walk"), clip("pointUp", W("eighteen"))], to=[1.6, -3.0]),          # hero walks across the square, off centre
], push([-5.2, 4.0, 11.0], [-4.4, 3.8, 9.0], [0.6, 4.2, -3.6], fov=57), crowds=WALKERS(),   # from the left, sign far right edge
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "kit_ui_pop_0", "word": W("three"), "gain": -6}]))

t = W("see")
shots.append(shot("03_see", t, "sq_day", [
    actor("hero", 2.4, -1.4, yaw=-14, talk=[t, W("citizen")], faces=[face(0, "neutralTalk"), wface(W("pass"), "smug"), wface(W("citizen"), "bigHappy")],
          clips=[clip("handUpQuick", W("pass"))]),
], close(2.4, -1.4, side=-1.6, dist=7.6, pushf=0.07), crowds=WALKERS(), sfx=[{"type": "pop_b", "at": 0}]))

t = W("citizen")
shots.append(shot("04_fail", t, "sq_day", [
    actor("hero", -3.0, -1.2, yaw=22, talk=[t, W("out")], faces=[face(0, "worried"), wface(W("out"), "deadpan")], clips=[clip("shrugOut", W("Fail"))]),
], med(-3.0, -1.2, side=2.8, dist=11.0),                                                                # medium from the right, not the sign
   crowds=[crowd("water", 10, [-12, -17, 12, -9], facing=0, mood="worried", walk=0.35, walkDir=0, bothWays=True, speed=0.14)],
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "click", "word": W("out"), "gain": -4}]))

t = W("And", "nobody")
shots.append(shot("05_nobody", t, "sq_day", [
    actor("hero", 1.8, -3.2, yaw=-18, talk=[t, W("law")], faces=[face(0, "worried"), wface(W("law"), "blank")], clips=[clip("shrugOut", W("knows"))]),
], tilt([-6.5, 1.4, 12.5], [4.4, 2.2, -4.0], [-4.2, 9.0, -8.6]),                                     # low angle rising from hero to the law sign and clock tower
   crowds=WALKERS(), sfx=[{"type": "whoosh_short", "at": 0}, {"type": "clock_tick", "at": 0, "dur": 1.8, "gain": -13}]))

t = W("But", "here's")
shots.append(shot("06_weird", t, "sq_day", [
    actor("hero", 0.2, -0.8, yaw=4, talk=[t, W("part")], faces=[face(0, "neutralTalk"), wface(W("weird"), "smug")], clips=[clip("handUpQuick", W("weird"))]),
], push([1.4, 6.0, -6.6], [0.9, 5.8, -5.8], [0.0, 4.8, -0.8], fov=54),                                # over Noah's shoulder, looking past him at the square
   crowds=WALKERS(), sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "pop_c", "word": W("weird")}]))

t = W("says", "passing", "all")
shots.append(shot("07_rumour", t, "sq_day", [
    actor("hero", -2.6, -2.8, yaw=64, talk=[t, W("three")], faces=[face(0, "neutralTalk"), wface(W("passing"), "angryTalk")],
          clips=[held("walk"), clip("pointUp", W("lets"))], to=[0.6, -2.4]),                            # profile walk across frame with a point
], push([2.8, 4.2, 7.8], [1.0, 4.0, 7.4], [0.4, 3.9, -2.6], fov=57), crowds=WALKERS(), sfx=[{"type": "pop_soft", "at": 0}]))

t = W("mayor's", "job")
shots.append(shot("08_mayor_job", t, "sq_day", [
    actor("hero", 0.8, -1.6, yaw=-8, talk=[t, W("Noah")], faces=[face(0, "bigHappy"), wface(W("job"), "laugh")],
          clips=[clip("armsUp", W("job")), clip("wave", W("Noah"))]),
], push([-3.4, 6.0, 14.6], [-2.6, 5.4, 12.4], [0.8, 5.2, -2.6], fov=58),                            # high angle from the left, sign out at the edge
   crowds=WALKERS(), sfx=[{"type": "bell_pop", "word": W("job")}, {"type": "pop_soft_in", "at": 0}]))

# ================================================================ B. NOAH, EMMA AND LIAM'S DATE (day town square)
t = W("I", "turn")
shots.append(shot("09_noah", t, "sq_day", [
    actor("hero", -0.8, -8.4, yaw=0, talk=[t, W("today")], faces=[face(0, "neutralTalk"), wface(W("today"), "bigHappy")],
          clips=[held("walk"), clip("armsUp", W("today"))], to=[-0.8, -2.4]),                          # walks up to the camera from the plaza
], push([1.8, 2.6, 5.2], [1.4, 3.2, 7.4], [-0.8, 4.2, -3.4], fov=56), crowds=WALKERS(),
   sfx=[{"type": "kit_ui_confirm_0", "at": 0, "gain": -10}, {"type": "bell_pop", "word": W("today"), "gain": -4}]))

t = W("two.")
shots.append(shot("10_two", t, "sq_day", [
    actor("hero", -2.2, -1.4, yaw=26, talk=[t, W("only")], faces=[face(0, "neutralTalk"), wface(W("two"), "worried")],
          clips=[clip("handUpQuick", W("only")), clip("shrugOut", W("two"))]),
], close(-2.2, -1.4, side=-1.5, dist=7.6, pushf=0.07), crowds=WALKERS(),
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "kit_ui_toggle_0", "word": W("two"), "gain": -9}]))

t = W("childhood")
shots.append(shot("11_emma", t, "sq_day", [
    actor("hero", -2.0, -1.6, yaw=40, talk=[t, W("Liam")], faces=[face(0, "neutralTalk"), wface(W("Emma"), "bigHappy")]),
    actor("emma", 1.8, -2.2, yaw=-34, faces=[face(0, "happyArcs")], clips=[clip("wave", W("Liam"))]),
], whip([0.2, 4.4, 10.6], [0.2, 4.2, -1.8], 2.6, [0.2, 4.2, 9.6], fov=56, pan=2), crowds=WALKERS(),   # whip-in on the two of them
   sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "pop_b", "word": W("Emma")}]))

t = W("went", "first")
shots.append(shot("12_liam", t, "sq_day", [
    actor("liam", -3.4, -4.6, yaw=30, talk=[t, W("first")], faces=[face(0, "neutralTalk"), wface(W("Liam"), "bigHappy")],
          clips=[held("walk"), clip("wave", W("first"))], to=[-1.8, -2.0]),
    actor("hero", 2.0, -1.4, yaw=-24, faces=[face(0, "bigHappy")]),
], med(-1.0, -2.2, side=3.6, dist=11.8, h=4.6, fov=57), crowds=WALKERS(),
   sfx=[{"type": "kit_step_concrete_1", "word": W("went"), "gain": -7}, {"type": "pop_soft_in", "at": 0}]))

t = W("dog")
shots.append(shot("13_dog", t, "sq_day", [
    actor("liam", -2.0, -2.0, yaw=16, talk=[W("Say"), W("something")], faces=[face(0, "worried"), wface(W("Say"), "nervous")], clips=[clip("beg", W("Say"))]),
    actor("dog", 0.3, -1.9, yaw=-22, faces=[face(0, "blank"), wface(W("something"), "happyArcs")], clips=[held("dogSit"), held("dogWag")]),
], push([0.8, 4.2, 8.2], [0.4, 4.0, 7.2], [-0.9, 3.7, -1.95], fov=54),                                 # low two-shot of Liam and the dog
   crowds=WALKERS(), sfx=[{"type": "kit_ui_pop_0", "at": 0, "gain": -8}, {"type": "pop_c", "word": W("dog")}]))

t = W("he", "begged")
shots.append(shot("14_woof", t, "sq_day", [
    actor("dog", 0.3, -1.9, yaw=-10, faces=[face(0, "bigHappy"), wface(W("Woof"), "scream")], clips=[held("dogSit"), held("dogWag"), clip("bark", W("Woof"))]),
    actor("liam", -2.0, -2.2, yaw=24, talk=[t, W("begged")], faces=[face(0, "worried"), wface(W("wallet"), "hollowShock")], clips=[clip("reachForward", W("took"))]),
], close(0.3, -1.9, side=-1.7, dist=6.8, ty=3.4, h=4.2, pushf=0.08, fov=54),                         # close on the dog; bark lands on "Woof"
   crowds=WALKERS(), camera_shake=1,
   vfx=[dict(props(dict(shape="box", pos=[0.2, 2.5, -0.8], size=[1.0, 0.62, 0.34], color="#7a4a2a"),
                   dict(shape="box", pos=[0.2, 2.5, -0.61], size=[0.34, 0.3, 0.08], color="#f2c94c")), follow=0)],
   sfx=[{"type": "dog_bark", "word": W("Woof")}, {"type": "pop_b", "at": 0}, {"type": "money", "word": W("wallet"), "gain": -8}]))

t = W("It", "rejected")
shots.append(shot("15_reject", t, "sq_day", [
    actor("liam", -2.4, -2.2, yaw=28, talk=[t, W("him")], faces=[face(0, "angryFrown")], clips=[clip("pointUp", W("rejected"))]),
    actor("dog", 0.6, -2.0, yaw=-30, faces=[face(0, "smug")], clips=[held("runLeaning")], to=[6.2, -5.6]),
], med(-0.8, -2.1, side=-3.4, dist=11.8, h=4.2, fov=57),                                              # from the left: dog bolts across frame
   crowds=WALKERS(), sfx=[{"type": "kit_whoosh_1", "at": 0, "gain": -7}, {"type": "kit_step_concrete_2", "at": 0, "gain": -8}]))

t = W("a", "criminal")
shots.append(shot("16_criminal", t, "sq_day", [
    actor("liam", -1.2, -2.0, yaw=6, talk=[t, W("born")], faces=[face(0, "angryTalk"), wface(W("born"), "smug")], clips=[clip("handUpQuick", W("criminal"))]),
], whip([-2.9, 5.4, 7.4], [-1.2, 4.6, -2.0], -1.4, [-2.5, 4.8, 6.6], fov=62, pan=2),                  # whip-in close-up, angry -> smug
   crowds=WALKERS(), sfx=[{"type": "riser", "word": W("born"), "lead": 1.84}, {"type": "bell_pop", "word": W("born")}]))

# ================================================================ C. NOAH AND EMMA AT THE PARK BENCH (night)
t = W("turn", "I", "met")
shots.append(shot("17_turn", t, "park_night", [
    actor("emma", -3.9, -1.35, yaw=0, faces=[face(0, "neutralTalk")], clips=[held("sit")]),
    actor("hero", -1.6, -8.2, yaw=0, talk=[t, W("bench")], faces=[face(0, "neutralTalk"), wface(W("night"), "worried")],
          clips=[held("walk")], to=[-1.9, -2.8]),
], push([3.2, 4.6, 16.5], [2.2, 4.3, 13.6], [-2.2, 3.8, -3.0], fov=60),
   crowds=[crowd("water", 6, [-14, -3.0, -8, -0.4], facing=0, mood="calm", walk=0.0)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_step_grass_0", "at": 0, "gain": -8}, {"type": "pop_soft_in", "at": 0}]))

t = W("at", "night")
shots.append(shot("18_bench", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=14, faces=[face(0, "neutralTalk"), wface(W("late"), "worried")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-14, talk=[W("You're"), W("late")], faces=[face(0, "neutralTalk"), wface(W("You're"), "smug")], clips=[held("sit")]),
], med(-3.2, -1.4, side=-2.4, dist=10.2, h=4.0, ty=3.4, pushf=0.13, fov=56),                        # two-shot from the left
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "pop_c", "word": W("You're")}]))

t = W("late")
shots.append(shot("19_late", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-10, talk=[t, W("said")], faces=[face(0, "smug"), wface(W("said"), "deadpan")], clips=[held("sit")]),
], close(-2.3, -1.35, side=1.3, dist=7.0, ty=3.2, h=4.0, pushf=0.07),                               # close from the right (opposite side)
   sfx=[{"type": "pop_soft", "at": 0}]))

t = W("was", "looking")
shots.append(shot("20_flowers", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=16, talk=[t, W("flowers")], faces=[face(0, "worried"), wface(W("flowers"), "nervous")],
          clips=[held("sit"), clip("handUpQuick", W("flowers"))]),
], whip([-2.6, 4.4, 7.6], [-4.1, 3.3, -1.35], 1.3, [-2.8, 4.2, 6.8], fov=52, pan=2),                # whip-in close on Noah
   vfx=[dict(props(dict(shape="box", pos=[-5.2, 3.2, -0.75], size=[0.2, 1.0, 0.2], color="#3f8f4a"),
                   dict(shape="cyl", pos=[-5.2, 3.95, -0.75], size=[0.42, 0.5], color="#ff5a6a"),
                   dict(shape="cyl", pos=[-5.65, 3.7, -0.7], size=[0.34, 0.4], color="#ffd23a"),
                   dict(shape="cyl", pos=[-4.8, 3.72, -0.72], size=[0.34, 0.42], color="#ff8ac2")), follow=0)],
   sfx=[{"type": "pop_b", "word": W("flowers")}]))

t = W("they're", "illegal")
shots.append(shot("21_illegal", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=12, talk=[t, W("eight")], faces=[face(0, "worried"), wface(W("illegal"), "hollowShock")],
          clips=[held("sit"), clip("handUpQuick", W("illegal"))]),
], close(-4.1, -1.35, side=-1.5, dist=7.0, ty=3.2, h=4.0, pushf=0.07),
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "click", "word": W("eight"), "gain": -4}]))

t = W("laughed")
shots.append(shot("22_laugh", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-8, faces=[face(0, "dotSmile"), wface(W("laughed"), "laugh")], clips=[held("sit"), clip("laughShake", W("laughed"))]),
], push([-0.6, 4.0, 9.0], [-0.9, 4.0, 7.2], [-2.9, 3.3, -1.35], fov=54),                            # two heads move into frame as she laughs
   sfx=[{"type": "kit_ui_pop_1", "at": 0, "gain": -7}, {"type": "pop_soft", "word": W("laughed")}]))

t = W("Noah", "And", "behind")
shots.append(shot("23_same", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-8, talk=[t, W("same")], faces=[face(0, "dotSmile"), wface(W("same"), "happyArcs")], clips=[held("sit")]),
    actor("hero", -4.1, -1.35, yaw=14, faces=[face(0, "worried")], clips=[held("sit")]),
], med(-3.2, -1.4, side=2.8, dist=10.6, h=4.0, ty=3.4, pushf=0.13, fov=56),
   sfx=[{"type": "pop_c", "at": 0}]))

t = W("dog", "crept")
shots.append(shot("24_creep", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=8, talk=[t, W("folder")], faces=[face(0, "neutralTalk"), wface(W("dog"), "blank")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-8, faces=[face(0, "neutralTalk")], clips=[held("sit")]),
    actor("dog", -7.0, -4.9, yaw=-90, faces=[face(0, "smug")], clips=[held("dogCreep")], to=[6.5, -4.9]),
], push([3.6, 6.6, 13.2], [2.8, 6.0, 11.4], [-1.8, 3.3, -3.8], fov=60),                              # low wide: dog creeps behind the bench
   vfx=[dict(props(dict(shape="box", pos=[-8.25, 2.45, -4.9], size=[0.16, 0.85, 1.15], color="#e0b45a"),
                   dict(shape="box", pos=[-8.25, 2.86, -4.9], size=[0.18, 0.16, 0.8], color="#b01c1c")), follow=2)],
   sfx=[{"type": "whoosh_short", "at": 0}, {"type": "kit_step_grass_2", "at": 0, "gain": -9}, {"type": "pop_soft", "word": W("folder"), "gain": -4}]))

t = W("That's", "when")
shots.append(shot("25_story", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-12, talk=[t, W("story")], faces=[face(0, "neutralTalk"), wface(W("story"), "worried")], clips=[held("sit")]),
    actor("hero", -4.1, -1.35, yaw=16, faces=[face(0, "worried")], clips=[held("sit")]),
], push([-1.0, 4.6, 9.8], [-1.5, 4.3, 8.4], [-3.0, 3.7, -1.4], fov=56),                              # over Emma's shoulder toward Noah, lamp between them
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "kit_ui_toggle_0", "at": 0, "gain": -12}]))

# ================================================================ D. THE MAYOR'S STORY AND HIS OFFICE
t = W("ago")
shots.append(shot("26_years", t, "office", [
    actor("mayor", 0.0, -5.7, yaw=0, faces=[face(0, "hollowShock"), wface(W("rejected"), "worried"), wface(W("date"), "scream")], clips=[clip("handUpQuick", W("rejected"))]),
    actor("dog", 2.6, -5.9, yaw=-14, faces=[face(0, "smug")], clips=[held("dogSit"), held("dogWag")]),
], push([4.2, 3.4, 12.6], [3.2, 3.8, 10.6], [0.4, 4.2, -5.6], fov=58),                               # low angle from the right
   sfx=[{"type": "transition", "at": 0}, {"type": "camera_shutter", "word": W("rejected"), "gain": -5}, {"type": "kit_ui_error_0", "word": W("date"), "gain": -8}]))

t = W("third", "date")
shots.append(shot("27_three", t, "sq_evening", [
    actor("mayor", 0.0, -5.2, yaw=0, faces=[face(0, "angryTalk"), wface(W("three"), "grittedAngry")], clips=[clip("armsUp", W("three"))]),
], tilt([5.2, 2.0, 12.4], [0.4, 3.2, -6.0], [0.2, 6.4, -8.4], fov=60),                              # low angle tilting up to the TV wall
   crowds=[crowd("water", 18, [-12, -4.5, 12, -1.0], facing=180, mood="worried", walk=0.0),
           crowd("fire", 12, [-13, -16, 13, -10], facing=0, mood="calm", walk=0.3, walkDir=0, bothWays=True, speed=0.14)],
   sfx=[{"type": "transition", "at": 0}, {"type": "riser", "word": W("three"), "lead": 1.84}, {"type": "pop_b", "word": W("three")}]))

t = W("go", "on", "three")
shots.append(shot("28_drag", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=14, talk=[t, W("ours")], faces=[face(0, "neutralTalk"), wface(W("could"), "scream")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-8, faces=[face(0, "worried"), wface(W("could"), "scream")], clips=[held("sit")]),
    actor("mayor", 3.2, -6.8, yaw=-20, faces=[face(0, "angryTalk"), wface(W("finish"), "grittedAngry")], clips=[held("walk")], to=[1.0, -2.4]),
], push([3.0, 3.2, 12.0], [2.2, 3.4, 10.0], [-1.8, 3.8, -3.0], fov=58),                              # mayor storms in from the right, low camera
   sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "kit_step_grass_3", "at": 0, "gain": -8}, {"type": "crowd_panic", "word": W("ours"), "dur": 1.4, "gain": -20}]))

t = W("ours")
shots.append(shot("29_office", t, "office", [
    actor("hero", -1.7, -2.2, yaw=8, talk=[t, W("office")], faces=[face(0, "worried")]),
    actor("emma", 1.7, -2.2, yaw=-8, faces=[face(0, "worried"), wface(W("office"), "nervous")]),
    actor("mayor", 0.0, -5.7, yaw=0, faces=[face(0, "angryFrown")], clips=[clip("armsUp", W("dragged"))]),
], push([5.0, 7.8, 13.6], [4.2, 7.0, 11.6], [0.0, 4.2, -3.2], fov=60),                               # high wide shot of the office
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_door_close_0", "at": 0, "gain": -6}, {"type": "pop_soft_in", "word": W("dragged")}]))

t = W("office")
shots.append(shot("30_noah_say", t, "office", [
    actor("mayor", 0.0, -5.6, yaw=0, talk=[t, W("Noah")], faces=[face(0, "angryFrown"), wface(W("Noah"), "angryTalk")], clips=[clip("handUpQuick", t)]),
    actor("hero", 1.9, -2.4, yaw=-18, faces=[face(0, "worried")]),
], push([3.2, 4.6, 1.6], [2.6, 4.6, 0.8], [-0.4, 4.6, -4.4], fov=54),                                # over Noah's shoulder toward the mayor
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "kit_wood_knock_0", "word": W("Noah"), "gain": -8}]))

t = W("said", "you're")
shots.append(shot("31_problem", t, "office", [
    actor("mayor", 0.0, -5.6, yaw=0, talk=[t, W("problem")], faces=[face(0, "angryFrown"), wface(W("problem"), "grittedAngry")], clips=[clip("pointUp", W("you're"))]),
], whip([-1.9, 4.2, 2.4], [0.0, 4.6, -5.6], 1.0, [-1.5, 4.2, 1.6], fov=62, pan=2),                  # whip-in low close-up of the mayor pointing
   sfx=[{"type": "pop_b", "at": 0}, {"type": "kit_hit_soft_0", "word": W("problem"), "gain": -5}]))

t = W("more", "good")
shots.append(shot("32_gooddate", t, "office", [
    actor("hero", -1.6, -2.2, yaw=12, talk=[t, W("mine")], faces=[face(0, "worried"), wface(W("date"), "smug"), wface(W("mine"), "bigHappy")], clips=[clip("handUpQuick", W("mine"))]),
    actor("mayor", 1.9, -5.7, yaw=-6, faces=[face(0, "worried"), wface(W("mine"), "hollowShock")]),
], push([1.6, 4.4, 7.6], [1.0, 4.2, 6.6], [-0.4, 4.2, -3.6], fov=58),                                # side two-shot across the desk
   sfx=[{"type": "pop_c", "at": 0}, {"type": "bell_pop", "word": W("mine"), "gain": -4}]))

# ================================================================ E. THE FILES, THE REVEAL AND THE CHASE
t = W("mine")
shots.append(shot("33_flicker", t, "office_tv", [
    actor("hero", -3.4, -2.0, yaw=14, talk=[t, W("flickered")], faces=[face(0, "worried"), wface(W("flickered"), "scream")]),
    actor("emma", 3.4, -2.0, yaw=-14, faces=[face(0, "worried"), wface(W("flickered"), "scream")]),
    actor("mayor", 0.0, -5.6, yaw=0, faces=[face(0, "hollowShock"), wface(W("TV"), "scream")]),
], whip([5.2, 5.4, 13.2], [0.0, 5.0, -5.0], 2.4, [4.2, 5.0, 10.8], fov=58, pan=2),
   vfx=[dict(type="tvwall", pos=[0, 7.6, -9.7], size=[15, 7.0], mode="flicker", start=4)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_ui_glitch_0", "at": 0, "gain": -5}, {"type": "kit_ui_glitch_1", "word": W("flickered"), "gain": -4}]))

t = W("flickered")
shots.append(shot("34_files", t, "office_tv", [
    actor("hero", -3.4, -2.2, yaw=12, talk=[t, W("screens")], faces=[face(0, "worried"), wface(W("files"), "scream")]),
    actor("emma", 3.6, -2.2, yaw=-12, faces=[face(0, "worried")]),
    actor("mayor", 0.0, -5.4, yaw=0, faces=[face(0, "hollowShock")], clips=[clip("shrugOut", W("files"))]),
], push([0.2, 4.4, 10.4], [0.0, 4.4, 8.4], [0.0, 6.6, -9.0], fov=60),                                # push past the mayor to the file wall
   vfx=[dict(type="tvwall", pos=[0, 7.4, -9.75], size=[15, 7.0], mode="files", start=-100)],
   sfx=[{"type": "pop_b", "at": 0}, {"type": "kit_ui_maximize_0", "word": W("files"), "gain": -6}]))

t = W("screens")
shots.append(shot("35_rejection", t, "sq_evening", [
    actor("hero", 3.4, -2.6, yaw=-12, faces=[face(0, "worried"), wface(W("tears"), "scream")]),
    actor("emma", 5.0, -2.8, yaw=-16, faces=[face(0, "worried")]),
    actor("mayor", -2.4, -3.2, yaw=14, faces=[face(0, "hollowShock"), wface(W("tears"), "scream")], clips=[clip("shrugOut", W("tears"))]),
], push([3.0, 5.8, 15.5], [2.4, 5.4, 13.4], [0.0, 6.8, -8.0], fov=60),                               # wide evening square, warm lamps, big file wall
   crowds=[crowd("water", 12, [-12, -3.2, 1.0, -1.2], facing=180, mood="stunned", walk=0.0),
           crowd("fire", 12, [-12, -6.5, 12, -3.4], facing=180, mood="stunned", walk=0.0)],
   vfx=[dict(type="tvwall", pos=[0.8, 9.4, -11.5], size=[15, 8.0], mode="files", start=-100)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_ui_glitch_2", "at": 0, "gain": -6}, {"type": "crowd_panic", "word": W("town"), "dur": 2.2, "gain": -17}]))

t = W("his", "rejection")
shots.append(shot("36_tears", t, "sq_evening", [], push([-1.6, 6.2, 4.4], [-1.2, 6.2, 2.4], [0.2, 6.6, -11.0], fov=54),
   crowds=[], vfx=[dict(type="tvwall", pos=[0.2, 6.6, -11.0], size=[12.5, 6.6], mode="one", screen=1, start=-100)],
   sfx=[{"type": "pop_c", "at": 0}, {"type": "kit_ui_error_0", "word": W("rejection"), "gain": -5}]))

t = W("poem")
shots.append(shot("37_poem", t, "sq_evening", [], push([0.2, 6.7, 4.0], [0.2, 6.7, 1.6], [0.2, 6.6, -11.0], fov=54),
   crowds=[], vfx=[dict(type="tvwall", pos=[0.2, 6.6, -11.0], size=[12.5, 6.6], mode="one", screen=2, start=-100)],
   sfx=[{"type": "pop_b", "at": 0}, {"type": "kit_ui_error_0", "word": W("poem"), "gain": -5}]))

t = W("They", "chased")
chase_actors = [actor("mayor", -5.0, -3.6, yaw=180, faces=[face(0, "scream")], clips=[held("runLeaning")], to=[-4.4, -14.0])]
for i, name in enumerate(CROWD10):
    x = 0.2 + i * 0.96
    z = 2.6 - (i % 3) * 1.1
    chase_actors.append(actor(name, round(x, 2), round(z, 2), yaw=180,
                              faces=[face(0, "angryFrown"), face(10, "angryTalk")], clips=[held("runAngry")],
                              to=[round(x * 0.82, 2), round(z - 12.0, 2)]))
shots.append(shot("38_chase", t, "sq_evening", chase_actors,
   push([0.4, 5.4, 12.0], [0.2, 4.8, 9.2], [-1.6, 4.0, -6.0], fov=62),                                # tracking low shot: crowd runs at the camera
   crowds=[crowd("water", 10, [-12, -10, 12, -5], facing=180, mood="angry", run=True)],
   vfx=[dict(type="tvwall", pos=[0.8, 9.4, -11.5], size=[15, 8.0], mode="files", start=-100)],
   camera_shake=1,
   sfx=[{"type": "crowd_panic", "at": 0, "dur": 2.6, "gain": -13}, {"type": "kit_step_concrete_0", "at": 0, "gain": -6},
        {"type": "whoosh_air", "at": 0, "gain": -8}, {"type": "pop_soft_in", "at": 0}]))

t = W("crashed")
crash_actors = [actor("mayor", -1.4, -4.4, yaw=190, faces=[face(0, "scream")], clips=[held("runLeaning")], to=[-3.6, -7.6])]
for i, name in enumerate(CROWD10[:4]):
    x = -5.6 + i * 2.4
    crash_actors.append(actor(name, round(x, 2), round(2.2 - (i % 2) * 1.2, 2), yaw=185,
                               faces=[face(0, "angryFrown"), face(9, "angryTalk")], clips=[held("runAngry")],
                               to=[round(x * 0.9, 2), round(-6.4 - (i % 2) * 0.8, 2)]))
shots.append(shot("39_sign", t, "sq_crash", crash_actors,
   push([2.6, 4.2, 13.8], [2.0, 3.8, 11.4], [-3.6, 4.2, -7.6], fov=60),
   crowds=[],
   vfx=[dict(type="signCrash", pos=[-4.2, 0.0, -8.6], start=0, hit=31, dir="left", scale=1.15, dust=1.0)],
   camera_shake=3,
   sfx=[{"type": "kit_wood_knock_0", "at": 0, "gain": -5}, {"type": "kit_metal_0", "word": W("down"), "gain": -6},
        {"type": "crowd_panic", "at": 0, "dur": 2.4, "gain": -16}, {"type": "pop_b", "at": 0}]))

# ================================================================ F. THE NEXT MORNING (park)
t = W("next", "morning")
shots.append(shot("40_morning", t, "park_morning", [
    actor("hero", -4.1, -1.35, yaw=14, talk=[t, W("bench")], faces=[face(0, "bigHappy"), wface(W("bench"), "dotSmile")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-14, faces=[face(0, "happyArcs")], clips=[held("sit")]),
], push([2.6, 4.8, 15.6], [1.8, 4.4, 13.0], [-2.6, 3.6, -2.6], fov=60),                              # warm morning wide
   crowds=[crowd("water", 6, [-14, -3.0, -8, -0.4], facing=0, mood="calm", walk=0.0)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_bird_0", "at": 0, "gain": -9}, {"type": "kit_bird_1", "word": W("morning"), "gain": -10},
        {"type": "pop_soft_in", "at": 0}]))

t = W("So", "does")
shots.append(shot("41_count", t, "park_morning", [
    actor("hero", -4.1, -1.35, yaw=12, talk=[t, W("asked")], faces=[face(0, "neutralTalk"), wface(W("count"), "worried"), wface(W("now"), "dotSmile")],
          clips=[held("sit"), clip("handUpQuick", W("count"))]),
], close(-4.1, -1.35, side=1.4, dist=7.0, ty=3.2, h=4.0, pushf=0.07),
   sfx=[{"type": "pop_soft_in", "at": 0}]))

t = W("asked")
shots.append(shot("42_fourth", t, "park_morning", [
    actor("emma", -2.3, -1.35, yaw=-10, talk=[W("Guess"), W("need")], faces=[face(0, "dotSmile"), wface(W("fourth"), "laugh")],
          clips=[held("sit"), clip("laughShake", W("fourth"))]),
], whip([-0.8, 4.2, 7.8], [-2.3, 3.3, -1.35], -1.4, [-1.0, 4.0, 7.0], fov=52, pan=2),
   sfx=[{"type": "pop_b", "at": 0}, {"type": "bell_pop", "word": W("fourth"), "gain": -5}]))

t = W("fourth")
shots.append(shot("43_said_emma", t, "park_morning", [
    actor("hero", -4.1, -1.35, yaw=14, faces=[face(0, "bigHappy"), wface(W("Emma"), "laugh")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-14, talk=[t, W("Emma")], faces=[face(0, "happyArcs"), wface(W("Emma"), "laugh")], clips=[held("sit"), held("laughShake")]),
], med(-3.2, -1.4, side=2.4, dist=10.2, h=4.0, ty=3.5, pushf=0.13, fov=56),
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "kit_ui_confirm_0", "word": W("Emma"), "gain": -10}]))

# ================================================================ G. CODA: MAYOR DOG (day, mayor's office)
def hat(x):
    return [dict(shape="cyl", pos=[x, 3.32, -5.5], size=[1.15, 0.2], color="#1c1a20"),
            dict(shape="cyl", pos=[x, 4.05, -5.5], size=[0.78, 1.35], color="#1c1a20"),
            dict(shape="cyl", pos=[x, 3.52, -5.5], size=[0.82, 0.22], color="#b01c2e")]

DOG_X = 0.0
t = W("Now", "our", "new")
shots.append(shot("44_newmayor", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-6, faces=[face(0, "smug"), wface(W("mayor"), "bigHappy")], clips=[held("dogWag")]),
    actor("hero", -2.8, -2.2, yaw=26, talk=[t, W("criminal")], faces=[face(0, "bigHappy"), wface(W("town"), "laugh")]),
    actor("emma", -1.2, -2.0, yaw=-6, faces=[face(0, "happyArcs"), wface(W("town"), "laugh")]),
], push([4.4, 3.2, 13.2], [3.4, 3.8, 10.8], [0.6, 4.6, -4.8], fov=60),                                # low wide: the dog sits at the mayor's desk with the top hat
   crowds=[crowd("water", 8, [-8, -4.4, -4.4, -1.8], facing=0, mood="happy", walk=0.0),
           crowd("fire", 8, [5.0, -4.4, 9, -1.8], facing=0, mood="happy", walk=0.0)],
   vfx=[props(*hat(DOG_X))],
   sfx=[{"type": "pop_b", "at": 0}, {"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -17}, {"type": "kit_ui_confirm_0", "at": 0, "gain": -9}]))

t = W("in", "town")
shots.append(shot("45_thedog", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-4, faces=[face(0, "smug"), wface(W("dog"), "bigHappy")], clips=[held("dogWag"), clip("bark", W("dog"))]),
], push([2.4, 4.0, 2.4], [1.8, 3.8, 1.2], [DOG_X, 3.3, -5.5], fov=56),                               # close-up of the dog mayor; bark on "dog"
   vfx=[props(*hat(DOG_X))],
   sfx=[{"type": "pop_c", "at": 0}, {"type": "dog_bark", "word": W("dog"), "gain": -4}, {"type": "camera_shutter", "at": 0, "gain": -8}]))

t = W("who", "leaked")
shots.append(shot("46_leaked", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-10, faces=[face(0, "smug"), wface(W("files"), "laugh")], clips=[held("dogWag")]),
    actor("hero", 5.0, -1.8, yaw=-24, talk=[t, W("files")], faces=[face(0, "worried"), wface(W("leaked"), "smug"), wface(W("files"), "deadpan")], clips=[clip("pointUp", W("leaked"))]),
], push([6.4, 4.6, 10.4], [5.4, 4.4, 8.6], [2.0, 4.6, -5.4], fov=58),                               # from the right: Noah points, the dog grins
   vfx=[dict(type="tvwall", pos=[0, 7.5, -9.75], size=[15, 6.8], mode="files", start=-100),
        props(*hat(DOG_X), dict(shape="box", pos=[DOG_X + 0.15, 2.55, -4.25], size=[1.15, 0.85, 0.16], color="#e0b45a"),
              dict(shape="box", pos=[DOG_X + 0.15, 2.98, -4.25], size=[0.8, 0.16, 0.18], color="#b01c1c"))],
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "kit_ui_glitch_3", "at": 0, "gain": -9}, {"type": "kit_ui_pop_0", "word": W("dog", "Liam"), "gain": -7}]))

t = W("dog", "Liam")
shots.append(shot("47_wallet", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-16, faces=[face(0, "smug"), wface(W("wants"), "laugh")], clips=[held("dogWag")]),
    actor("liam", 2.8, -2.4, yaw=10, talk=[t, W("his")], faces=[face(0, "worried"), wface(W("still"), "angryTalk")], clips=[clip("reachForward", W("wants"))]),
], whip([3.8, 4.8, 9.0], [1.4, 4.6, -4.8], -2.4, [2.8, 4.5, 7.2], fov=56, pan=2),                    # whip-in: Liam reaches for his wallet
   vfx=[props(*hat(DOG_X), dict(shape="box", pos=[DOG_X + 0.55, 2.62, -4.25], size=[1.0, 0.62, 0.34], color="#7a4a2a", rotY=-16),
             dict(shape="box", pos=[DOG_X + 0.62, 2.62, -4.06], size=[0.34, 0.3, 0.08], color="#f2c94c", rotY=-16))],
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "money", "word": W("wallet"), "gain": -9}, {"type": "kit_ui_error_0", "word": W("back"), "gain": -9}]))

t = W("wallet", "back")
shots.append(shot("48_back", t, "office_day", [
    actor("liam", 4.6, -2.4, yaw=-34, talk=[t, W("back")], faces=[face(0, "angryTalk"), wface(W("back"), "angryFrown")], clips=[clip("pointUp", W("back"))]),
    actor("dog", DOG_X, -5.5, yaw=-12, faces=[face(0, "smug"), wface(W("back"), "laugh")], clips=[held("dogWag")]),
], close(4.6, -2.4, side=-1.7, dist=8.0, ty=4.3, h=4.9, pushf=0.06, fov=56),                        # close on Liam; holds through the silent end
   vfx=[props(*hat(DOG_X))],
   sfx=[{"type": "pop_b", "at": 0}, {"type": "kit_ui_error_0", "word": W("back"), "gain": -9}]))

# ---------------------------------------------------------------- finish
for s in shots:
    lvl = s.pop("camera_shake", 0)
    if lvl:
        amp = [[0.03, 0.45], [0.05, 0.8], [0.07, 1.1]][min(lvl, 3) - 1]
        s["camera"]["shake"] = [{"f0": 0, "f1": 150, "ampDeg": amp, "mode": "random", "decay": 0.8 if lvl < 3 else 0.68}]
for s in shots:
    if s["id"] == "27_three":
        s.pop("vfx", None)

story = {
    "audio": "audio/three-dates.wav",
    "width": 720,
    "height": 1280,
    "names": ["Noah", "Emma", "Liam"],
    "sfx": ["Woof", "Crack"],
    "endHoldFrames": 32,
    "shots": shots,
}
(HERE / "story.json").write_text(json.dumps(story, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"story.json: {len(shots)} shots, cues {shots[0]['cue']}..{shots[-1]['cue']}, last cue word '{WORDS[shots[-1]['cue']]}' (of {len(WORDS)} words)")
