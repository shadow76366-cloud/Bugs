#!/usr/bin/env python3
"""Builds projects/three-dates/story.json for "Three Dates Or Else" (script as given by the user, unchanged).

Run from the repository root:  python projects/three-dates/make_story.py
Word cues are found by phrase from script.txt, so the cues stay right if the script changes.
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
def look(sky, fog, hemi, key, post):
    return {"sky": sky, "fog": fog, "lights": {"hemi": hemi, "key": key}, "post": post}


NO_AO = {"toneMapping": "none", "exposure": 1.05, "bloom": {"strength": 0.30, "radius": 0.65, "threshold": 0.92},
         "grade": {"saturation": 1.15, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}}

DAY_BRIGHT = look(
    {"top": "#6fb8f2", "horizon": "#cfeaff", "gradientHeight": 0.5, "haze": "#e8f5ff", "hazeHeight": 0.05,
     "cloudLight": "#ffffff", "cloudDark": "#cadcee", "cloudCover": 0.5, "cloudScale": 1.15, "cloudSeed": 3},
    {"color": "#cfe2f4", "density": 0.0030},
    {"sky": "#eaf4ff", "ground": "#c2b29a", "intensity": 1.55},
    {"color": "#fff6e0", "intensity": 2.6, "from": [-0.45, 0.8, 0.65], "shadow": True},
    dict(NO_AO, exposure=1.06, bloom={"strength": 0.30, "radius": 0.6, "threshold": 0.92},
         grade={"saturation": 1.16, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.02, 1.0, 0.98], "gamma": 1, "vignette": 0}),
)

PARK_MORNING = look(
    {"top": "#7ac6f2", "horizon": "#e4f4e6", "gradientHeight": 0.5, "haze": "#f0f8e8", "hazeHeight": 0.05,
     "cloudLight": "#ffffff", "cloudDark": "#cfe2d4", "cloudCover": 0.45, "cloudScale": 1.15, "cloudSeed": 8},
    {"color": "#d6e8d8", "density": 0.0030},
    {"sky": "#f2f7ff", "ground": "#a8b090", "intensity": 1.6},
    {"color": "#fff2d8", "intensity": 2.5, "from": [0.42, 0.75, 0.62], "shadow": True},
    dict(NO_AO, exposure=1.08, bloom={"strength": 0.3, "radius": 0.6, "threshold": 0.95},
         grade={"saturation": 1.2, "contrast": 1.03, "lift": [0, 0, 0], "gain": [1.03, 1.02, 0.96], "gamma": 1, "vignette": 0}),
)

PARK_NIGHT = look(
    {"top": "#101a3c", "horizon": "#2e3f7a", "gradientHeight": 0.5, "haze": "#3e4f8e", "hazeHeight": 0.04,
     "cloudLight": "#4a5a9a", "cloudDark": "#162044", "cloudCover": 0.3, "cloudScale": 1.2, "cloudSeed": 5},
    {"color": "#1e2c56", "density": 0.0026},
    {"sky": "#6a7cc0", "ground": "#1a1c2c", "intensity": 1.25},
    {"color": "#ffe0b8", "intensity": 2.7, "from": [-0.42, 0.6, 0.8], "shadow": True},
    {"toneMapping": "none", "exposure": 1.1, "bloom": {"strength": 0.5, "radius": 0.8, "threshold": 0.88},
     "grade": {"saturation": 1.14, "contrast": 1.02, "lift": [0.008, 0.012, 0.035], "gain": [1.0, 1.0, 1.08], "gamma": 1, "vignette": 0}},
)

SQUARE_NIGHT = look(
    {"top": "#18224e", "horizon": "#4a4a9a", "gradientHeight": 0.5, "haze": "#6a5aa8", "hazeHeight": 0.04,
     "cloudLight": "#6a70b8", "cloudDark": "#1c2450", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 6},
    {"color": "#2a3260", "density": 0.0028},
    {"sky": "#7a86c8", "ground": "#2a2238", "intensity": 1.3},
    {"color": "#ffd9b8", "intensity": 2.8, "from": [0.35, 0.7, 0.78], "shadow": True},
    {"toneMapping": "none", "exposure": 1.08, "bloom": {"strength": 0.30, "radius": 0.7, "threshold": 0.95},
     "grade": {"saturation": 1.14, "contrast": 1.02, "lift": [0.01, 0.01, 0.03], "gain": [1.02, 1.0, 1.06], "gamma": 1, "vignette": 0}},
)

OFFICE = look(
    {"top": "#e8dcc0", "horizon": "#f2e6c8", "gradientHeight": 0.5, "haze": "#f2e6c8", "hazeHeight": 0.03,
     "cloudLight": "#fff6e0", "cloudDark": "#e8dcc0", "cloudCover": 0, "cloudScale": 1, "cloudSeed": 2},
    {"color": "#d8c8a8", "density": 0.0004},
    {"sky": "#ffe6c8", "ground": "#6a4a34", "intensity": 1.1},
    {"color": "#fff0d8", "intensity": 2.3, "from": [0.35, 0.75, 0.65], "shadow": True},
    dict(NO_AO, exposure=1.06, bloom={"strength": 0.4, "radius": 0.7, "threshold": 0.9},
         grade={"saturation": 1.08, "contrast": 1.02, "lift": [0.005, 0.004, 0], "gain": [1.06, 1.0, 0.92], "gamma": 1, "vignette": 0}),
)

OFFICE_DAY = look(
    OFFICE["sky"], {"color": "#e0d0b0", "density": 0.0003},
    {"sky": "#fff0d8", "ground": "#7a5a40", "intensity": 1.45},
    {"color": "#fff4e2", "intensity": 2.7, "from": [-0.35, 0.8, 0.6], "shadow": True},
    dict(NO_AO, exposure=1.09, bloom={"strength": 0.35, "radius": 0.6, "threshold": 0.93},
         grade={"saturation": 1.14, "contrast": 1.02, "lift": [0, 0, 0], "gain": [1.04, 1.0, 0.95], "gamma": 1, "vignette": 0}),
)

OFFICE_TV = look(
    OFFICE["sky"], {"color": "#5a5c80", "density": 0.0006},
    {"sky": "#8a94c8", "ground": "#3a2c3c", "intensity": 0.9},
    {"color": "#c8d8ff", "intensity": 1.2, "from": [0.2, 0.7, 0.8], "shadow": True},
    {"toneMapping": "none", "exposure": 1.08, "bloom": {"strength": 0.34, "radius": 0.7, "threshold": 0.92},
     "grade": {"saturation": 1.16, "contrast": 1.02, "lift": [0.004, 0.006, 0.02], "gain": [0.98, 1.0, 1.1], "gamma": 1, "vignette": 0}},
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


def push(pos0, pos1, target, fov=47, ease="linear"):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos0, "target": target},
                                 {"u": 1, "pos": pos1, "target": target, "ease": ease}]}


def med(x, z, side=3.2, dist=11.6, h=4.5, ty=3.9, pushf=0.14, fov=47):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def close(x, z, side=1.4, dist=7.8, h=5.0, ty=4.7, pushf=0.06, fov=47):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def wide(x, z, side=6.0, dist=22.0, h=7.5, ty=4.6, pushf=0.12, fov=47):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def whip(pos, target, side, to_pos=None, fov=47):
    keys = [{"f": -1, "pos": pos, "target": [target[0] + side, target[1], target[2]]},
            {"f": 4, "pos": pos, "target": target, "ease": "easeOutCubic"},
            {"u": 1, "pos": to_pos or pos, "target": target, "ease": "linear"}]
    return {"fov": fov, "keys": keys}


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

# ================================================================ A. THE LAW (day town square)
t = W("In", "this")
shots.append(shot("01_town", t, "sq_day", [
    actor("hero", -1.5, -4.2, yaw=0, talk=[t, W("eighteen")], faces=[face(0, "neutralTalk"), wface(W("three"), "bigHappy")],
          clips=[held("walk"), clip("handUpQuick", W("three"))], to=[-1.5, -1.2]),
], push([5.2, 8.0, 16.5], [4.4, 7.4, 14.2], [1.8, 6.2, -10.0]), crowds=WALKERS(),
   sfx=[{"type": "kit_bird_0", "at": 0, "gain": -11}, {"type": "kit_step_concrete_0", "at": 0, "gain": -8}, {"type": "pop_soft_in", "at": 0}]))

t = W("three", "government")
shots.append(shot("02_law_sign", t, "sq_day", [
    actor("hero", -1.4, -2.6, yaw=18, talk=[t, W("eighteen")], faces=[face(0, "neutralTalk"), wface(W("eighteen"), "worried")],
          clips=[clip("pointUp", W("three"))]),
], push([3.2, 4.8, 9.0], [2.7, 4.6, 7.6], [-2.6, 4.5, -4.6]), crowds=WALKERS(),
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "kit_ui_pop_0", "word": W("three"), "gain": -6}]))

t = W("You", "see")
shots.append(shot("03_see", t, "sq_day", [
    actor("hero", 0.4, -1.6, yaw=-6, talk=[t, W("citizen")], faces=[face(0, "neutralTalk"), wface(W("pass"), "smug"), wface(W("citizen"), "bigHappy")],
          clips=[clip("handUpQuick", W("pass"))]),
], med(0.4, -1.6, side=3.2, dist=11.2), crowds=WALKERS(), sfx=[{"type": "pop_b", "at": 0}]))

t = W("Fail")
shots.append(shot("04_fail", t, "sq_day", [
    actor("hero", -1.6, -1.2, yaw=5, talk=[t, W("out")], faces=[face(0, "worried"), wface(W("out"), "deadpan")]),
], close(-1.6, -1.2, side=1.4, dist=7.6, pushf=0.06),
   crowds=[crowd("water", 10, [-12, -17, 12, -9], facing=0, mood="worried", walk=0.35, walkDir=0, bothWays=True, speed=0.14)],
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "click", "word": W("out"), "gain": -4}]))

t = W("And", "nobody")
shots.append(shot("05_nobody", t, "sq_day", [
    actor("hero", 0.5, -3.6, yaw=0, talk=[t, W("law")], faces=[face(0, "worried"), wface(W("law"), "blank")], clips=[clip("shrugOut", W("knows"))]),
], push([6.4, 8.4, 17.0], [5.6, 7.8, 15.0], [3.2, 6.6, -12.0]), crowds=WALKERS(),
   sfx=[{"type": "whoosh_short", "at": 0}, {"type": "clock_tick", "at": 0, "dur": 1.8, "gain": -13}]))

t = W("But", "here's")
shots.append(shot("06_weird", t, "sq_day", [
    actor("hero", -1.2, -1.0, yaw=8, talk=[t, W("part")], faces=[face(0, "neutralTalk"), wface(W("weird"), "smug")], clips=[clip("handUpQuick", W("weird"))]),
], close(-1.2, -1.0, side=2.0, dist=7.4, pushf=0.06), crowds=WALKERS(),
   sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "pop_c", "word": W("weird")}]))

t = W("Rumour")
shots.append(shot("07_rumour", t, "sq_day", [
    actor("hero", -1.0, -2.0, yaw=8, talk=[t, W("three")], faces=[face(0, "neutralTalk"), wface(W("passing"), "angryTalk")],
          clips=[clip("pointUp", W("passing"))]),
], med(-1.0, -2.0, side=-3.0, dist=11.4), crowds=WALKERS(), sfx=[{"type": "pop_soft", "at": 0}]))

t = W("lets", "you")
shots.append(shot("08_mayor_job", t, "sq_day", [
    actor("hero", 0.2, -2.6, yaw=0, talk=[t, W("job")], faces=[face(0, "bigHappy"), wface(W("job"), "laugh")], clips=[clip("armsUp", W("job"))]),
], push([4.6, 6.4, 15.0], [3.8, 5.9, 13.0], [2.4, 6.4, -11.0]), crowds=WALKERS(),
   sfx=[{"type": "bell_pop", "word": W("job")}, {"type": "pop_soft_in", "at": 0}]))

# ================================================================ B. NOAH, EMMA AND LIAM'S DATE (day town square)
t = W("My", "name")
shots.append(shot("09_noah", t, "sq_day", [
    actor("hero", -1.5, -1.5, yaw=8, talk=[t, W("Noah")], faces=[face(0, "neutralTalk"), wface(W("Noah"), "bigHappy")], clips=[clip("wave", W("Noah"))]),
], close(-1.5, -1.5, side=1.4, dist=7.8), crowds=WALKERS(), sfx=[{"type": "pop_soft_in", "at": 0}]))

t = W("I", "turn")
shots.append(shot("10_bday", t, "sq_day", [
    actor("hero", 0.0, -2.0, yaw=0, talk=[t, W("today")], faces=[face(0, "neutralTalk"), wface(W("today"), "bigHappy")], clips=[clip("armsUp", W("eighteen"))]),
], med(0.0, -2.0, side=2.6, dist=11.0), crowds=WALKERS(),
   sfx=[{"type": "kit_ui_confirm_0", "at": 0, "gain": -10}, {"type": "bell_pop", "word": W("today"), "gain": -4}]))

t = W("I've", "only")
shots.append(shot("11_two", t, "sq_day", [
    actor("hero", -1.5, -1.2, yaw=8, talk=[t, W("two")], faces=[face(0, "neutralTalk"), wface(W("two"), "worried")], clips=[clip("handUpQuick", W("only"))]),
], close(-1.5, -1.2, side=1.4, dist=7.6), crowds=WALKERS(), sfx=[{"type": "pop_soft", "at": 0}]))

t = W("My", "third")
shots.append(shot("12_emma", t, "sq_day", [
    actor("hero", -1.6, -1.4, yaw=32, talk=[t, W("crush")], faces=[face(0, "neutralTalk"), wface(W("Emma"), "bigHappy")]),
    actor("emma", 1.5, -2.0, yaw=-28, faces=[face(0, "happyArcs")], clips=[clip("wave", W("Emma"))]),
], med(0.0, -1.7, side=2.4, dist=11.2), crowds=WALKERS(),
   sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "pop_b", "word": W("Emma")}]))

t = W("My", "friend", "Liam")
shots.append(shot("13_liam", t, "sq_day", [
    actor("liam", -2.2, -4.4, yaw=8, talk=[t, W("Liam")], faces=[face(0, "neutralTalk"), wface(W("Liam"), "bigHappy")],
          clips=[held("walk"), clip("wave", W("Liam"))], to=[-2.2, -2.2]),
    actor("hero", 1.8, -1.2, yaw=-22, faces=[face(0, "bigHappy")]),
], med(-1.2, -2.0, side=3.4, dist=11.8), crowds=WALKERS(),
   sfx=[{"type": "kit_step_concrete_1", "word": W("went"), "gain": -7}, {"type": "pop_soft_in", "at": 0}]))

t = W("He", "matched")
shots.append(shot("14_dog", t, "sq_day", [
    actor("liam", -1.8, -2.2, yaw=10, talk=[t, W("dog")], faces=[face(0, "neutralTalk"), wface(W("dog"), "worried")]),
    actor("dog", -0.1, -2.0, yaw=-14, faces=[face(0, "happyArcs"), wface(W("dog"), "smug")], clips=[held("dogSit"), held("dogWag")]),
], med(-1.1, -2.1, side=2.8, dist=11.0), crowds=WALKERS(),
   sfx=[{"type": "kit_ui_pop_0", "at": 0, "gain": -8}, {"type": "pop_c", "word": W("dog")}]))

t = W("Say", "something")
shots.append(shot("15_say", t, "sq_day", [
    actor("liam", -1.7, -2.0, yaw=10, talk=[t, W("something")], faces=[face(0, "worried"), wface(W("something"), "nervous")], clips=[clip("beg", t)]),
    actor("dog", 0.4, -1.9, yaw=-16, faces=[face(0, "blank")], clips=[held("dogSit"), held("dogWag")]),
], push([0.6, 4.4, 8.6], [0.2, 4.3, 7.8], [-0.7, 3.8, -1.9]), crowds=WALKERS(),
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "whoosh_quick", "at": 0, "gain": -8}]))

t = W("he", "begged")
shots.append(shot("16_begged", t, "sq_day", [
    actor("dog", 0.3, -1.9, yaw=-12, faces=[face(0, "blank"), wface(W("begged"), "happyArcs")], clips=[held("dogSit"), held("dogWag")]),
], push([1.6, 3.2, 6.0], [1.4, 3.0, 5.2], [0.3, 2.2, -1.9]),
   crowds=[crowd("water", 8, [-12, -17, 12, -10], facing=0, mood="calm", walk=0.4, walkDir=0, bothWays=True, speed=0.14)],
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "kit_ui_toggle_0", "at": 0, "gain": -10}]))

t = W("Woof")
shots.append(shot("17_woof", t, "sq_day", [
    actor("dog", 0.3, -1.9, yaw=-8, faces=[face(0, "bigHappy"), wface(t, "scream")], clips=[held("dogSit"), held("dogWag"), clip("bark", t)]),
], push([1.4, 3.2, 5.8], [1.2, 3.0, 5.0], [0.3, 2.2, -1.9]),
   crowds=[crowd("water", 8, [-12, -17, 12, -10], facing=0, mood="calm", walk=0.35, walkDir=0, bothWays=True, speed=0.14)],
   camera_shake=1, sfx=[{"type": "dog_bark", "word": t}, {"type": "pop_b", "at": 0}]))

t = W("Then", "it", "took")
shots.append(shot("18_wallet", t, "sq_day", [
    actor("liam", -2.5, -2.0, yaw=24, talk=[t, W("wallet")], faces=[face(0, "neutralTalk"), wface(W("wallet"), "hollowShock")], clips=[clip("reachForward", W("took"))]),
    actor("dog", -0.3, -2.2, yaw=16, faces=[face(0, "smug")], clips=[held("dogSit"), held("dogWag")]),
], med(-1.2, -2.1, side=2.6, dist=11.2), crowds=WALKERS(),
   vfx=[dict(props(dict(shape="box", pos=[-0.1, 2.5, -0.85], size=[1.0, 0.62, 0.34], color="#7a4a2a"),
                   dict(shape="box", pos=[-0.1, 2.5, -0.66], size=[0.34, 0.3, 0.08], color="#f2c94c")), follow=1)],
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "money", "word": W("wallet"), "gain": -8}]))

t = W("It", "rejected")
shots.append(shot("19_reject", t, "sq_day", [
    actor("liam", -2.5, -2.4, yaw=34, talk=[t, W("him")], faces=[face(0, "angryFrown")], clips=[clip("pointUp", W("rejected"))]),
    actor("dog", 0.6, -2.0, yaw=-30, faces=[face(0, "smug")], clips=[held("runLeaning")], to=[5.8, -5.2]),
], med(-0.6, -2.1, side=3.6, dist=12.0), crowds=WALKERS(),
   sfx=[{"type": "kit_whoosh_1", "at": 0, "gain": -7}, {"type": "kit_step_concrete_2", "at": 0, "gain": -8}]))

t = W("and", "robbed")
shots.append(shot("20_robbed", t, "sq_day", [
    actor("liam", -1.8, -2.2, yaw=10, talk=[t, W("him")], faces=[face(0, "angryTalk"), wface(W("robbed"), "grittedAngry")], clips=[clip("armsUp", W("robbed"))]),
], close(-1.8, -2.2, side=1.5, dist=7.8), crowds=WALKERS(),
   sfx=[{"type": "kit_punch_light_0", "word": W("robbed"), "gain": -8}, {"type": "pop_soft_in", "at": 0}]))

t = W("And", "a", "criminal")
shots.append(shot("21_criminal", t, "sq_day", [
    actor("liam", -1.2, -2.0, yaw=6, talk=[t, W("born")], faces=[face(0, "angryTalk"), wface(W("born"), "smug")], clips=[clip("handUpQuick", W("criminal"))]),
], close(-1.2, -2.0, side=-1.6, dist=7.8), crowds=WALKERS(),
   sfx=[{"type": "riser", "word": W("born"), "lead": 1.84}, {"type": "bell_pop", "word": W("born")}]))

# ================================================================ C. NOAH AND EMMA AT THE PARK BENCH (night)
t = W("Then", "came")
shots.append(shot("22_turn", t, "park_night", [
    actor("emma", -3.9, -1.35, yaw=0, faces=[face(0, "neutralTalk")], clips=[held("sit")]),
    actor("hero", -1.6, -8.2, yaw=0, talk=[t, W("night")], faces=[face(0, "neutralTalk"), wface(W("night"), "worried")],
          clips=[held("walk")], to=[-1.9, -2.8]),
], push([2.6, 4.8, 15.5], [1.8, 4.5, 13.0], [-2.2, 3.8, -3.0]),
   crowds=[crowd("water", 6, [-14, -3.0, -8, -0.4], facing=0, mood="calm", walk=0.0)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_step_grass_0", "at": 0, "gain": -8}, {"type": "pop_soft_in", "at": 0}]))

t = W("I", "met", "Emma")
shots.append(shot("23_bench", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=12, talk=[t, W("night")], faces=[face(0, "neutralTalk"), wface(W("Emma"), "bigHappy")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-12, faces=[face(0, "neutralTalk"), wface(W("bench"), "dotSmile")], clips=[held("sit")]),
], med(-3.2, -1.4, side=2.6, dist=10.2, h=4.2, ty=3.5, pushf=0.12),
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "kit_step_grass_1", "word": W("bench"), "gain": -9}]))

t = W("You're", "five")
shots.append(shot("24_late", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-8, talk=[t, W("late")], faces=[face(0, "smug"), wface(W("late"), "deadpan")], clips=[held("sit")]),
], close(-2.3, -1.35, side=-1.3, dist=7.6, ty=4.6, h=4.9, pushf=0.06),
   sfx=[{"type": "pop_soft", "at": 0}]))

t = W("she", "said")
shots.append(shot("25_flowers", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=12, talk=[t, W("flowers")], faces=[face(0, "worried"), wface(W("flowers"), "nervous")], clips=[held("sit"), clip("handUpQuick", W("flowers"))]),
], close(-4.1, -1.35, side=1.3, dist=7.8, ty=4.6, h=4.9, pushf=0.06),
   vfx=[dict(props(dict(shape="box", pos=[-5.2, 3.2, -0.75], size=[0.2, 1.0, 0.2], color="#3f8f4a"),
                   dict(shape="cyl", pos=[-5.2, 3.95, -0.75], size=[0.42, 0.5], color="#ff5a6a"),
                   dict(shape="cyl", pos=[-5.65, 3.7, -0.7], size=[0.34, 0.4], color="#ffd23a"),
                   dict(shape="cyl", pos=[-4.8, 3.72, -0.72], size=[0.34, 0.42], color="#ff8ac2")), follow=0)],
   sfx=[{"type": "pop_b", "word": W("flowers")}]))

t = W("Turns", "out")
shots.append(shot("26_illegal", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=12, talk=[t, W("eight")], faces=[face(0, "worried"), wface(W("illegal"), "hollowShock")], clips=[held("sit"), clip("handUpQuick", W("illegal"))]),
], close(-4.1, -1.35, side=1.7, dist=8.0, ty=4.6, h=4.9, pushf=0.06),
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "click", "word": W("eight"), "gain": -4}]))

t = W("She", "laughed")
shots.append(shot("27_laugh", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-8, talk=[t, W("laughed")], faces=[face(0, "dotSmile"), wface(W("laughed"), "laugh")], clips=[held("sit"), clip("laughShake", W("laughed"))]),
], close(-2.3, -1.35, side=-1.4, dist=7.4, ty=4.6, h=4.9, pushf=0.06),
   sfx=[{"type": "kit_ui_pop_1", "at": 0, "gain": -7}, {"type": "pop_soft", "word": W("laughed")}]))

t = W("You're", "still")
shots.append(shot("28_same", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-8, talk=[t, W("Noah")], faces=[face(0, "dotSmile"), wface(W("same"), "happyArcs")], clips=[held("sit")]),
], close(-2.3, -1.35, side=-1.5, dist=7.4, ty=4.6, h=4.9, pushf=0.06),
   sfx=[{"type": "pop_c", "at": 0}]))

t = W("And", "behind")
shots.append(shot("29_creep", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=8, talk=[t, W("folder")], faces=[face(0, "neutralTalk"), wface(W("dog"), "blank")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-8, faces=[face(0, "neutralTalk")], clips=[held("sit")]),
    actor("dog", -7.0, -4.9, yaw=-90, faces=[face(0, "smug")], clips=[held("dogCreep")], to=[6.5, -4.9]),
], push([3.0, 6.8, 13.6], [2.4, 6.2, 11.8], [-1.8, 3.4, -3.6]),
   vfx=[dict(props(dict(shape="box", pos=[-8.25, 2.45, -4.9], size=[0.16, 0.85, 1.15], color="#e0b45a"),
                   dict(shape="box", pos=[-8.25, 2.86, -4.9], size=[0.18, 0.16, 0.8], color="#b01c1c")), follow=2)],
   sfx=[{"type": "whoosh_short", "at": 0}, {"type": "kit_step_grass_2", "at": 0, "gain": -9}, {"type": "pop_soft", "word": W("folder"), "gain": -4}]))

t = W("That's", "when")
shots.append(shot("30_story", t, "park_night", [
    actor("emma", -2.3, -1.35, yaw=-8, talk=[t, W("story")], faces=[face(0, "neutralTalk"), wface(W("story"), "worried")], clips=[held("sit")]),
    actor("hero", -4.1, -1.35, yaw=12, faces=[face(0, "worried")], clips=[held("sit")]),
], med(-3.2, -1.4, side=-2.4, dist=10.0, h=4.2, ty=3.5, pushf=0.12),
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "kit_ui_toggle_0", "at": 0, "gain": -12}]))

# ================================================================ D. THE MAYOR'S STORY AND HIS OFFICE
t = W("Years", "ago")
shots.append(shot("31_years", t, "office", [
    actor("mayor", 0.0, -5.7, yaw=0, faces=[face(0, "hollowShock"), wface(W("rejected"), "worried"), wface(W("date"), "scream")], clips=[clip("handUpQuick", W("rejected"))]),
    actor("dog", 2.6, -5.9, yaw=-14, faces=[face(0, "smug")], clips=[held("dogSit"), held("dogWag")]),
], med(0.4, -5.6, side=3.6, dist=13.0, h=4.9, ty=4.2, pushf=0.12),
   sfx=[{"type": "transition", "at": 0}, {"type": "camera_shutter", "word": W("rejected"), "gain": -5}, {"type": "kit_ui_error_0", "word": W("date"), "gain": -8}]))

t = W("So", "he", "made")
shots.append(shot("32_three", t, "sq_evening", [
    actor("mayor", 0.0, -5.2, yaw=0, faces=[face(0, "angryTalk"), wface(W("three"), "grittedAngry")], clips=[clip("armsUp", W("three"))]),
], push([3.4, 7.4, 14.5], [2.6, 6.8, 12.4], [0.2, 5.0, -7.5]),
   crowds=[crowd("water", 18, [-12, -4.5, 12, -1.0], facing=180, mood="worried", walk=0.0),
           crowd("fire", 12, [-13, -16, 13, -10], facing=0, mood="calm", walk=0.3, walkDir=0, bothWays=True, speed=0.14)],
   vfx=[dict(type="tvwall", pos=[0, 10.5, -13.5], size=[14, 7.5], mode="files", start=-100)], 
   sfx=[{"type": "transition", "at": 0}, {"type": "riser", "word": W("three"), "lead": 1.84}, {"type": "pop_b", "word": W("three")}]))

t = W("Before", "we", "could")
shots.append(shot("33_drag", t, "park_night", [
    actor("hero", -4.1, -1.35, yaw=12, talk=[t, W("ours")], faces=[face(0, "neutralTalk"), wface(W("could"), "scream")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-8, faces=[face(0, "worried"), wface(W("could"), "scream")], clips=[held("sit")]),
    actor("mayor", 2.4, -6.6, yaw=-20, faces=[face(0, "angryTalk"), wface(W("finish"), "grittedAngry")], clips=[held("walk")], to=[0.6, -2.6]),
], push([2.6, 5.0, 11.0], [2.0, 4.7, 9.6], [-1.8, 3.8, -3.0]),
   sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "kit_step_grass_3", "at": 0, "gain": -8}, {"type": "crowd_panic", "word": W("ours"), "dur": 1.4, "gain": -20}]))

t = W("he", "dragged")
shots.append(shot("34_office", t, "office", [
    actor("hero", -1.7, -2.2, yaw=8, talk=[t, W("office")], faces=[face(0, "worried")]),
    actor("emma", 1.7, -2.2, yaw=-8, faces=[face(0, "worried"), wface(W("office"), "nervous")]),
    actor("mayor", 0.0, -5.7, yaw=0, faces=[face(0, "angryFrown")], clips=[clip("armsUp", W("dragged"))]),
], push([3.4, 5.2, 12.4], [2.6, 4.8, 10.4], [0.0, 4.2, -3.2]),
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_door_close_0", "at": 0, "gain": -6}, {"type": "pop_soft_in", "word": W("dragged")}]))

t = W("Noah", "he", "said")
shots.append(shot("35_noah_say", t, "office", [
    actor("mayor", 0.0, -5.6, yaw=0, talk=[t, W("said")], faces=[face(0, "angryTalk"), wface(W("said"), "angryFrown")], clips=[clip("handUpQuick", t)]),
], push([1.7, 5.0, 3.8], [1.5, 4.8, 2.8], [0.0, 4.6, -5.6]),
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "kit_wood_knock_0", "word": W("said"), "gain": -8}]))

t = W("you're", "a", "problem")
shots.append(shot("36_problem", t, "office", [
    actor("mayor", 0.0, -5.6, yaw=0, talk=[t, W("problem")], faces=[face(0, "angryFrown"), wface(W("problem"), "grittedAngry")], clips=[clip("pointUp", t)]),
], push([-1.5, 4.9, 2.6], [-1.3, 4.7, 1.8], [0.0, 4.6, -5.6]),
   sfx=[{"type": "pop_b", "at": 0}, {"type": "kit_hit_soft_0", "word": W("problem"), "gain": -5}]))

t = W("One", "more", "good")
shots.append(shot("37_gooddate", t, "office", [
    actor("hero", -1.6, -2.2, yaw=8, talk=[t, W("mine")], faces=[face(0, "worried"), wface(W("date"), "smug"), wface(W("mine"), "bigHappy")], clips=[clip("handUpQuick", W("mine"))]),
    actor("mayor", 1.9, -5.7, yaw=-6, faces=[face(0, "worried"), wface(W("mine"), "hollowShock")]),
], push([-2.9, 5.0, 6.4], [-2.3, 4.7, 5.2], [-0.6, 4.3, -3.4]),
   sfx=[{"type": "pop_c", "at": 0}, {"type": "bell_pop", "word": W("mine"), "gain": -4}]))

# ================================================================ E. THE FILES, THE REVEAL AND THE CHASE
t = W("Then", "every")
shots.append(shot("38_flicker", t, "office_tv", [
    actor("hero", -3.4, -2.0, yaw=14, talk=[t, W("flickered")], faces=[face(0, "worried"), wface(W("flickered"), "scream")]),
    actor("emma", 3.4, -2.0, yaw=-14, faces=[face(0, "worried"), wface(W("flickered"), "scream")]),
    actor("mayor", 0.0, -5.6, yaw=0, faces=[face(0, "hollowShock"), wface(W("screens"), "scream")]),
], push([4.4, 5.2, 12.8], [3.6, 4.9, 10.8], [0.0, 5.0, -5.0]),
   vfx=[dict(type="tvwall", pos=[0, 7.6, -9.7], size=[15, 7.0], mode="flicker", start=4)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_ui_glitch_0", "at": 0, "gain": -5}, {"type": "kit_ui_glitch_1", "word": W("flickered"), "gain": -4}]))

t = W("His", "secret")
shots.append(shot("39_files", t, "office_tv", [
    actor("hero", -3.4, -2.2, yaw=12, talk=[t, W("screens")], faces=[face(0, "worried"), wface(W("files"), "scream")]),
    actor("emma", 3.6, -2.2, yaw=-12, faces=[face(0, "worried")]),
    actor("mayor", 0.0, -5.4, yaw=0, faces=[face(0, "hollowShock")], clips=[clip("shrugOut", W("files"))]),
], push([0.2, 5.0, 10.8], [0.0, 4.8, 9.0], [0.0, 6.2, -8.6]),
   vfx=[dict(type="tvwall", pos=[0, 7.4, -9.75], size=[15, 7.0], mode="files", start=-100)],
   sfx=[{"type": "pop_b", "at": 0}, {"type": "kit_ui_maximize_0", "word": W("files"), "gain": -6}]))

t = W("The", "whole", "town")
shots.append(shot("40_rejection", t, "sq_evening", [
    actor("hero", 3.0, -2.4, yaw=-12, talk=[t, W("tears")], faces=[face(0, "worried"), wface(W("rejection"), "scream")]),
    actor("emma", 4.8, -2.6, yaw=-16, faces=[face(0, "worried")]),
    actor("mayor", -2.2, -3.0, yaw=14, faces=[face(0, "hollowShock"), wface(W("tears"), "scream")], clips=[clip("shrugOut", W("tears"))]),
], push([2.8, 6.4, 14.5], [2.2, 6.0, 12.6], [0.0, 6.6, -8.0]),
   crowds=[crowd("water", 12, [-12, -3.2, 1.0, -1.2], facing=180, mood="stunned", walk=0.0),
           crowd("fire", 12, [-12, -6.5, 12, -3.4], facing=180, mood="stunned", walk=0.0)],
   vfx=[dict(type="tvwall", pos=[0.8, 9.4, -11.5], size=[15, 8.0], mode="files", start=-100)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_ui_glitch_2", "at": 0, "gain": -6}, {"type": "crowd_panic", "word": W("town"), "dur": 2.2, "gain": -17}]))

t = W("and", "the", "angry")
shots.append(shot("41_poem", t, "sq_evening", [], push([0.2, 6.7, 4.0], [0.2, 6.7, 1.6], [0.2, 6.6, -11.0]),
   crowds=[], vfx=[dict(type="tvwall", pos=[0.2, 6.6, -11.0], size=[12.5, 6.6], mode="one", screen=2, start=-100)],
   sfx=[{"type": "pop_c", "at": 0}, {"type": "kit_ui_error_0", "word": W("poem"), "gain": -5}]))

t = W("They", "chased")
chase_actors = [actor("mayor", -5.0, -3.6, yaw=180, faces=[face(0, "scream")], clips=[held("runLeaning")], to=[-4.4, -14.0])]
for i, name in enumerate(CROWD10):
    x = 0.2 + i * 0.96
    z = 2.6 - (i % 3) * 1.1
    chase_actors.append(actor(name, round(x, 2), round(z, 2), yaw=180,
                              faces=[face(0, "angryFrown"), face(10, "angryTalk")], clips=[held("runAngry")],
                              to=[round(x * 0.82, 2), round(z - 12.0, 2)]))
shots.append(shot("42_chase", t, "sq_evening", chase_actors,
   push([0.4, 6.4, 11.4], [0.2, 5.9, 9.2], [-1.2, 4.0, -6.0]),
   crowds=[crowd("water", 10, [-12, -10, 12, -5], facing=180, mood="angry", run=True)],
   vfx=[dict(type="tvwall", pos=[0.8, 9.4, -11.5], size=[15, 8.0], mode="files", start=-100)],
   camera_shake=1,
   sfx=[{"type": "crowd_panic", "at": 0, "dur": 2.6, "gain": -13}, {"type": "kit_step_concrete_0", "at": 0, "gain": -6},
        {"type": "whoosh_air", "at": 0, "gain": -8}, {"type": "pop_soft_in", "at": 0}]))

t = W("The", "law", "sign")
crash_actors = [actor("mayor", -1.4, -4.4, yaw=190, faces=[face(0, "scream")], clips=[held("runLeaning")], to=[-3.6, -7.6])]
for i, name in enumerate(CROWD10[:4]):
    x = -5.6 + i * 2.4
    crash_actors.append(actor(name, round(x, 2), round(2.2 - (i % 2) * 1.2, 2), yaw=185,
                               faces=[face(0, "angryFrown"), face(9, "angryTalk")], clips=[held("runAngry")],
                               to=[round(x * 0.9, 2), round(-6.4 - (i % 2) * 0.8, 2)]))
shots.append(shot("43_sign", t, "sq_crash", crash_actors,
   push([1.8, 5.6, 14.2], [1.4, 5.2, 12.2], [-3.6, 4.4, -7.6]),
   crowds=[],
   vfx=[dict(type="signCrash", pos=[-4.2, 0.0, -8.6], start=0, hit=20, dir="left", scale=1.15, dust=1.0)],
   camera_shake=1,
   sfx=[{"type": "kit_wood_knock_0", "at": 0, "gain": -5}, {"type": "kit_metal_0", "word": W("down"), "gain": -6},
        {"type": "crowd_panic", "at": 0, "dur": 2.4, "gain": -16}, {"type": "pop_b", "at": 0}]))

t = W("Crack")
crack_actors = [actor("mayor", -8.2, -6.4, yaw=165, faces=[face(0, "scream")]),
                actor("hero", 0.6, -1.6, yaw=-10, faces=[face(0, "hollowShock")]),
                actor("emma", 2.4, -1.8, yaw=-12, faces=[face(0, "scream")])]
for i, name in enumerate(CROWD10[:5]):
    crack_actors.append(actor(name, round(-1.0 + i * 1.5, 2), round(-3.0 - (i % 2) * 0.9, 2), yaw=200,
                              faces=[face(0, "hollowShock"), face(4, "scream")], clips=[clip("armsUp", W("Crack"))]))
shots.append(shot("44_crack", t, "sq_crash", crack_actors,
   push([-0.2, 5.4, 5.0], [-0.6, 4.6, 3.0], [-6.4, 2.2, -8.2]),
   crowds=[],
   vfx=[dict(type="signCrash", pos=[-4.2, 0.0, -8.6], start=-44, hit=-2, dir="left", scale=1.15, dust=0.7)],
   camera_shake=3,
   sfx=[{"type": "kit_bodyfall_0", "at": 0}, {"type": "kit_metal_1", "at": 0, "gain": -2}, {"type": "kit_wood_knock_1", "at": 0, "gain": -4}]))

# ================================================================ F. THE NEXT MORNING (park)
t = W("The", "next", "morning")
shots.append(shot("45_morning", t, "park_morning", [
    actor("hero", -4.1, -1.35, yaw=14, talk=[t, W("bench")], faces=[face(0, "bigHappy"), wface(W("bench"), "dotSmile")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-14, faces=[face(0, "happyArcs")], clips=[held("sit")]),
], push([2.2, 5.2, 14.8], [1.6, 4.8, 12.6], [-2.6, 3.6, -2.6]),
   crowds=[crowd("water", 6, [-14, -3.0, -8, -0.4], facing=0, mood="calm", walk=0.0)],
   sfx=[{"type": "transition", "at": 0}, {"type": "kit_bird_0", "at": 0, "gain": -9}, {"type": "kit_bird_1", "word": W("morning"), "gain": -10},
        {"type": "pop_soft_in", "at": 0}]))

t = W("So", "does")
shots.append(shot("46_count", t, "park_morning", [
    actor("hero", -4.1, -1.35, yaw=12, talk=[t, W("asked")], faces=[face(0, "neutralTalk"), wface(W("count"), "worried"), wface(W("now"), "dotSmile")],
          clips=[held("sit"), clip("handUpQuick", W("count"))]),
], close(-4.1, -1.35, side=1.4, dist=7.6, ty=4.6, h=4.9, pushf=0.06),
   sfx=[{"type": "pop_soft_in", "at": 0}]))

t = W("Guess", "we'll")
shots.append(shot("47_fourth", t, "park_morning", [
    actor("emma", -2.3, -1.35, yaw=-10, talk=[t, W("fourth")], faces=[face(0, "dotSmile"), wface(W("fourth"), "laugh")],
          clips=[held("sit"), clip("laughShake", W("fourth"))]),
], close(-2.3, -1.35, side=-1.5, dist=7.4, ty=4.6, h=4.9, pushf=0.06),
   sfx=[{"type": "pop_b", "at": 0}, {"type": "bell_pop", "word": W("fourth"), "gain": -5}]))

t = W("said", "Emma")
shots.append(shot("48_said_emma", t, "park_morning", [
    actor("hero", -4.1, -1.35, yaw=14, talk=[t, W("Emma")], faces=[face(0, "bigHappy"), wface(W("Emma"), "laugh")], clips=[held("sit")]),
    actor("emma", -2.3, -1.35, yaw=-14, faces=[face(0, "happyArcs"), wface(W("Emma"), "laugh")], clips=[held("sit"), held("laughShake")]),
], med(-3.2, -1.4, side=2.2, dist=10.2, h=4.2, ty=3.5, pushf=0.12),
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "kit_ui_confirm_0", "word": W("Emma"), "gain": -10}]))

# ================================================================ G. CODA: MAYOR DOG (day, mayor's office)
def hat(x):
    return [dict(shape="cyl", pos=[x, 3.32, -5.5], size=[1.15, 0.2], color="#1c1a20"),
            dict(shape="cyl", pos=[x, 4.05, -5.5], size=[0.78, 1.35], color="#1c1a20"),
            dict(shape="cyl", pos=[x, 3.52, -5.5], size=[0.82, 0.22], color="#b01c2e")]

DOG_X = 0.0
t = W("Now", "our", "new")
shots.append(shot("49_newmayor", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-6, faces=[face(0, "smug"), wface(W("mayor"), "bigHappy")], clips=[held("dogWag")]),
    actor("hero", -1.6, -2.2, yaw=18, talk=[t, W("town")], faces=[face(0, "bigHappy"), wface(W("town"), "laugh")]),
    actor("emma", 0.4, -2.0, yaw=-10, faces=[face(0, "happyArcs"), wface(W("town"), "laugh")]),
], push([3.6, 5.6, 12.8], [2.8, 5.1, 10.8], [0.6, 4.4, -4.6]),
   crowds=[crowd("water", 8, [-8, -4.4, -4.4, -1.8], facing=0, mood="happy", walk=0.0),
           crowd("fire", 8, [5.0, -4.4, 9, -1.8], facing=0, mood="happy", walk=0.0)],
   vfx=[props(*hat(DOG_X))],
   sfx=[{"type": "pop_b", "at": 0}, {"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -17}, {"type": "kit_ui_confirm_0", "at": 0, "gain": -9}]))

t = W("The", "dog", "And")
shots.append(shot("50_thedog", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-4, faces=[face(0, "smug"), wface(W("dog"), "bigHappy")], clips=[held("dogWag"), clip("bark", W("dog"))]),
], push([1.9, 4.5, 2.2], [1.6, 4.3, 1.2], [DOG_X, 3.2, -5.5]),
   vfx=[props(*hat(DOG_X))],
   sfx=[{"type": "pop_c", "at": 0}, {"type": "dog_bark", "word": W("dog"), "gain": -4}, {"type": "camera_shutter", "at": 0, "gain": -8}]))

t = W("And", "who", "leaked")
shots.append(shot("51_leaked", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-10, faces=[face(0, "smug"), wface(W("dog", "Liam"), "laugh")], clips=[held("dogWag")]),
    actor("hero", 5.0, -1.8, yaw=-24, talk=[t, W("files")], faces=[face(0, "worried"), wface(W("leaked"), "smug"), wface(W("files"), "deadpan")], clips=[clip("pointUp", W("leaked"))]),
], push([5.8, 5.2, 10.0], [4.8, 4.8, 8.4], [1.6, 4.6, -5.6]),
   vfx=[dict(type="tvwall", pos=[0, 7.5, -9.75], size=[15, 6.8], mode="files", start=-100),
        props(*hat(DOG_X), dict(shape="box", pos=[DOG_X + 0.15, 2.55, -4.25], size=[1.15, 0.85, 0.16], color="#e0b45a"),
              dict(shape="box", pos=[DOG_X + 0.15, 2.98, -4.25], size=[0.8, 0.16, 0.18], color="#b01c1c"))],
   sfx=[{"type": "pop_soft_in", "at": 0}, {"type": "kit_ui_glitch_3", "at": 0, "gain": -9}, {"type": "kit_ui_pop_0", "word": W("dog", "Liam"), "gain": -7}]))

t = W("Liam", "still")
shots.append(shot("52_wallet", t, "office_day", [
    actor("dog", DOG_X, -5.5, yaw=-16, faces=[face(0, "smug"), wface(W("back"), "laugh")], clips=[held("dogWag")]),
    actor("liam", 4.6, -2.4, yaw=-34, talk=[t, W("back")], faces=[face(0, "worried"), wface(W("wallet"), "angryTalk"), wface(W("back"), "angryFrown")], clips=[clip("reachForward", W("wants"))]),
], push([6.6, 5.4, 9.0], [5.4, 4.9, 7.4], [2.6, 4.4, -4.8]),
   vfx=[props(*hat(DOG_X), dict(shape="box", pos=[DOG_X + 0.55, 2.62, -4.25], size=[1.0, 0.62, 0.34], color="#7a4a2a", rotY=-16),
             dict(shape="box", pos=[DOG_X + 0.62, 2.62, -4.06], size=[0.34, 0.3, 0.08], color="#f2c94c", rotY=-16))],
   sfx=[{"type": "pop_soft", "at": 0}, {"type": "money", "word": W("wallet"), "gain": -9}, {"type": "kit_ui_error_0", "word": W("back"), "gain": -9}]))

# ---------------------------------------------------------------- finish
for s in shots:
    lvl = s.pop("camera_shake", 0)
    if lvl:
        amp = [[0.03, 0.45], [0.05, 0.8], [0.07, 1.1]][min(lvl, 3) - 1]
        s["camera"]["shake"] = [{"f0": 0, "f1": 150, "ampDeg": amp, "mode": "random", "decay": 0.8 if lvl < 3 else 0.68}]
for s in shots:
    if s["id"] == "32_three":
        s.pop("vfx", None)

story = {
    "audio": "audio/three-dates.wav",
    "names": ["Noah", "Emma", "Liam"],
    "sfx": ["Woof", "Crack"],
    "endHoldFrames": 32,
    "shots": shots,
}
(HERE / "story.json").write_text(json.dumps(story, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"story.json: {len(shots)} shots, cues {shots[0]['cue']}..{shots[-1]['cue']}, last cue word '{WORDS[shots[-1]['cue']]}' (of {len(WORDS)} words)")
