#!/usr/bin/env python3
"""Builds projects/nora-paints-the-night/story.json for "Nora Paints the Night".

Opening section only (first 30 seconds): shots for the words of the opening up to "No music."
The next shot (cue 89, "No laughter.") is written only as the boundary that closes the last shot;
the rest of the story is added after the storyboard is approved.

Run from the repository root:  python projects/nora-paints-the-night/make_story.py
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


def W(*phrase):
    """Index of the first word of the phrase in the script (word 0 = the first spoken word)."""
    p = [norm(x) for x in phrase]
    for i in range(len(WORDS) - len(p) + 1):
        if WORDS[i:i + len(p)] == p:
            return i
    raise SystemExit("phrase not in script.txt: " + " ".join(phrase))


# ---------------------------------------------------------------- looks (style: warm lamps, cool blue moon, medium brightness)
def look(sky, fog, hemi, key, post):
    return {"sky": sky, "fog": fog, "lights": {"hemi": hemi, "key": key}, "post": post}


BLUE = look(
    {"top": "#0c1832", "horizon": "#2c4c86", "gradientHeight": 0.5, "haze": "#3a5c98", "hazeHeight": 0.04,
     "cloudLight": "#3e5e96", "cloudDark": "#101c38", "cloudCover": 0.28, "cloudScale": 1.2, "cloudSeed": 4},
    {"color": "#1e3560", "density": 0.0032},
    {"sky": "#5c7cb8", "ground": "#1a2236", "intensity": 1.25},
    {"color": "#ffd2a0", "intensity": 2.5, "from": [-0.4, 0.55, 0.8], "shadow": True},
    {"toneMapping": "none", "exposure": 1.25, "bloom": {"strength": 0.55, "radius": 0.85, "threshold": 0.9},
     "grade": {"saturation": 1.15, "contrast": 1.04, "lift": [0.012, 0.018, 0.04], "gain": [1.0, 1.05, 1.2], "gamma": 1, "vignette": 0}},
)
RED = look(
    {"top": "#2a0f18", "horizon": "#962a2c", "gradientHeight": 0.5, "haze": "#a83c34", "hazeHeight": 0.04,
     "cloudLight": "#d06048", "cloudDark": "#3e1418", "cloudCover": 0.35, "cloudScale": 1.2, "cloudSeed": 6},
    {"color": "#5c2020", "density": 0.0034},
    {"sky": "#b3625a", "ground": "#2c1210", "intensity": 1.25},
    {"color": "#ffb88a", "intensity": 3.0, "from": [0.4, 0.55, 0.75], "shadow": True},
    {"toneMapping": "none", "exposure": 1.2, "bloom": {"strength": 0.6, "radius": 0.85, "threshold": 0.9},
     "grade": {"saturation": 1.2, "contrast": 1.04, "lift": [0.025, 0.01, 0.01], "gain": [1.2, 1.0, 0.95], "gamma": 1, "vignette": 0}},
)
GOLD = look(
    {"top": "#2c1e12", "horizon": "#c08a3a", "gradientHeight": 0.5, "haze": "#d49a44", "hazeHeight": 0.05,
     "cloudLight": "#f2c468", "cloudDark": "#4e3218", "cloudCover": 0.38, "cloudScale": 1.15, "cloudSeed": 8},
    {"color": "#6e4c24", "density": 0.0030},
    {"sky": "#c89c6c", "ground": "#2c1e12", "intensity": 1.25},
    {"color": "#ffd49a", "intensity": 2.8, "from": [-0.35, 0.6, 0.75], "shadow": True},
    {"toneMapping": "none", "exposure": 1.2, "bloom": {"strength": 0.55, "radius": 0.85, "threshold": 0.9},
     "grade": {"saturation": 1.18, "contrast": 1.03, "lift": [0.025, 0.018, 0.005], "gain": [1.18, 1.06, 0.9], "gamma": 1, "vignette": 0}},
)
GREY = look(
    {"top": "#3c3f46", "horizon": "#6c7078", "gradientHeight": 0.5, "haze": "#7c8088", "hazeHeight": 0.05,
     "cloudLight": "#8c9098", "cloudDark": "#4c5058", "cloudCover": 0.8, "cloudScale": 1.4, "cloudSeed": 5},
    {"color": "#6a6e76", "density": 0.006},
    {"sky": "#8c909a", "ground": "#3c3e42", "intensity": 1.45},
    {"color": "#c8ccd4", "intensity": 1.25, "from": [-0.3, 0.8, 0.6], "shadow": True},
    {"toneMapping": "none", "exposure": 1.22, "bloom": {"strength": 0.18, "radius": 0.6, "threshold": 0.98},
     "grade": {"saturation": 0.4, "contrast": 1.03, "lift": [0.015, 0.015, 0.025], "gain": [1.02, 1.03, 1.08], "gamma": 1, "vignette": 0}},
)

# ---------------------------------------------------------------- the old clock tower (props, stands in the street at z = -44)
TX, TZ = 3.5, -44.0


def TOWER():
    def box(pos, size, color, **kw):
        return dict(shape="box", pos=list(pos), size=list(size), color=color, **kw)

    def cyl(pos, size, color, **kw):
        return dict(shape="cyl", pos=list(pos), size=list(size), color=color, **kw)

    it = [
        box([TX, 1.3, TZ], [8.2, 2.6, 8.2], "#56545e"),                 # plinth
        box([TX, 13.1, TZ], [6.0, 21.0, 6.0], "#807e88"),               # shaft
        box([TX, 8.4, TZ], [6.7, 0.6, 6.7], "#8e8c96"),                 # stone bands
        box([TX, 15.0, TZ], [6.7, 0.6, 6.7], "#8e8c96"),
        box([TX, 23.2, TZ], [6.9, 0.7, 6.9], "#5e5c66"),
        box([TX, 26.2, TZ], [6.9, 5.4, 6.9], "#6a6872"),                # clock room
        cyl([TX, 26.2, TZ + 3.50], [2.5, 0.18], "#3a3840", rotX=90),    # bezel
        cyl([TX, 26.2, TZ + 3.58], [2.1, 0.22], "#ffe2a0", rotX=90, glow=0.8),  # lit clock face
        box([TX, 26.85, TZ + 3.80], [0.28, 1.5, 0.14], "#2a2420", rotZ=-20),
        box([TX + 0.42, 26.45, TZ + 3.80], [0.24, 1.05, 0.14], "#2a2420", rotZ=70),
        # battlements
        box([TX - 3.1, 29.4, TZ + 3.1], [1.2, 1.1, 1.2], "#5e5c66"), box([TX + 3.1, 29.4, TZ + 3.1], [1.2, 1.1, 1.2], "#5e5c66"),
        box([TX - 3.1, 29.4, TZ - 3.1], [1.2, 1.1, 1.2], "#5e5c66"), box([TX + 3.1, 29.4, TZ - 3.1], [1.2, 1.1, 1.2], "#5e5c66"),
        # slate roof, stepped
        box([TX, 29.3, TZ], [7.6, 0.7, 7.6], "#3c404e"),
        box([TX, 30.1, TZ], [6.2, 1.1, 6.2], "#3a3e4c"),
        box([TX, 31.2, TZ], [4.4, 1.2, 4.4], "#383c4a"),
        box([TX, 32.4, TZ], [2.6, 1.3, 2.6], "#363a48"),
        box([TX, 34.0, TZ], [0.5, 2.4, 0.5], "#c8a040"),                # spire
        # warm lit windows on the shaft
        box([TX - 1.6, 18.0, TZ + 3.06], [1.0, 2.0, 0.16], "#ffd890", glow=0.9),
        box([TX + 1.6, 18.0, TZ + 3.06], [1.0, 2.0, 0.16], "#ffd890", glow=0.9),
        box([TX, 11.0, TZ + 3.06], [1.0, 1.8, 0.16], "#ffd890", glow=0.8),
    ]
    return it


# ---------------------------------------------------------------- shore dress: a crate with Nora's jars of colour (props)
def JARS():
    x0, z0 = 0.2, -32.4
    it = [dict(shape="box", pos=[x0, 0.6, z0], size=[2.6, 1.2, 1.2], color="#6a4a30")]
    for k, col in enumerate(["#3b6cff", "#ff4a3a", "#ffcf3a", "#46c27a", "#b06cff"]):
        x = x0 + (k - 2) * 0.5
        it.append(dict(shape="cyl", pos=[x, 1.68, z0], size=[0.36, 0.95], color=col, glow=0.35))
        it.append(dict(shape="cyl", pos=[x, 2.22, z0], size=[0.30, 0.16], color="#2a2420"))
    return it


def props(*items):
    return {"type": "props", "items": [dict(i) for i in items]}


def STRINGLIGHTS(x0, z0, x1, z1, y=4.2, n=9, colors=("#ffd27a", "#ff7a6a", "#7affc4", "#7aaeff")):
    """a string of small glowing bulbs between two points (reusable)"""
    it = []
    for k in range(n):
        t = k / max(1, n - 1)
        x = x0 + (x1 - x0) * t
        z = z0 + (z1 - z0) * t
        it.append(dict(shape="box", pos=[round(x, 2), y, round(z, 2)], size=[0.18, 0.18, 0.18], color=colors[k % len(colors)], glow=0.9))
    # wire
    it.append(dict(shape="box", pos=[(x0 + x1) / 2, y + 0.05, (z0 + z1) / 2], size=[abs(x1 - x0) + 0.4, 0.06, 0.06], color="#2a2018"))
    return it


def FLAGS(x, z, colors=("#ff4a3a", "#3b6cff", "#ffcf3a", "#46c27a"), n=4, y=5.0, spacing=1.6):
    """a row of small flags on a pole (reusable)"""
    it = []
    for k in range(n):
        col = colors[k % len(colors)]
        it.append(dict(shape="box", pos=[x, y + k * 0.0, z - k * spacing], size=[0.06, 1.8, 0.06], color="#6a4a30"))
        it.append(dict(shape="box", pos=[x + 0.6, y + 1.2 - k * 0.15, z - k * spacing], size=[1.1, 0.7, 0.06], color=col, glow=0.2))
    return it


def EMBERS(centre, n=220, size=0.16, hot="#fff0b0", cool="#ffb040", gain=2.2, box=(44, 28, 44)):
    return {"type": "embers", "count": n, "box": list(box), "centre": list(centre), "size": size, "hot": hot, "cool": cool, "gain": gain}


# ---------------------------------------------------------------- scenes (set, look, props: defined once)
def street(overrides, lit, flames):
    return dict(set="fireStreet", look="NIGHT_EMBER", lookOverrides=overrides,
                setParams={"flames": flames, "houses": {"lit": lit}},
                shadow={"focus": [0, 0, -12], "extent": 56},
                vfx=[props(*TOWER()), props(*STRINGLIGHTS(-12, -6, -12, -30)), props(*FLAGS(-16, -8))])


SC = {
    "blue": street(BLUE, 0.8, True),
    "red": street(RED, 0.8, True),
    "gold": street(GOLD, 0.8, True),
    "grey": street(GREY, 0.04, False),
}


# ---------------------------------------------------------------- helpers
def toward(p, t, k):
    return [round(p[i] + (t[i] - p[i]) * k, 2) for i in range(3)]


def shot(id, cue, scene, actors, camera, **extra):
    s = {"id": id, "cue": cue}
    s.update(SC[scene] if isinstance(scene, str) else scene)
    base_vfx = list(s.get("vfx", []))
    s["actors"] = actors
    s["camera"] = camera
    s.update(extra)
    if "vfx" in extra:
        s["vfx"] = base_vfx + list(extra["vfx"])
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


def push(pos0, pos1, target, fov=47, ease="linear"):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos0, "target": target},
                                 {"u": 1, "pos": pos1, "target": target, "ease": ease}]}


def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, pushf=0.16, fov=47):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def close(x, z, side=1.6, dist=7.8, h=4.8, ty=4.7, pushf=0.07, fov=47):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def wide(x, z, side=7.0, dist=26.0, h=8.0, ty=4.5, pushf=0.15, fov=47):
    t = [x, ty, z]
    p0 = [round(x + side, 2), h, round(z + dist, 2)]
    return push(p0, toward(p0, t, pushf), t, fov=fov)


def whip(pos, target, side, to_pos=None, fov=47):
    keys = [{"f": -1, "pos": pos, "target": [target[0] + side, target[1], target[2]]},
            {"f": 4, "pos": pos, "target": target, "ease": "easeOutCubic"},
            {"u": 1, "pos": to_pos or pos, "target": target, "ease": "linear"}]
    return {"fov": fov, "keys": keys}


def crowd(palette, count, area, facing=0, **kw):
    c = {"palette": palette, "count": count, "area": area, "facing": facing}
    c.update(kw)
    return c


def talkers(area_fire, area_water=None, mood="calm", walk=0.5, speed=0.2, fire=14, water=10, **kw):
    """the town behind Nora: two walking bands at different depths, both ways"""
    c = [crowd("fire", fire, area_fire, facing=0, mood=mood, walk=walk, walkDir=0, bothWays=True, speed=speed, **kw)]
    if area_water:
        c.append(crowd("water", water, area_water, facing=0, mood=mood, walk=walk, walkDir=0, bothWays=True, speed=speed, **kw))
    return c


FIRE = {"type": "fire", "dur": "shot", "gain": -15}
shots = []

# ================================================================ 01. the law of the town (0.00 - 1.84 s)
t = W("in", "this")
shots.append(shot("01_town", t, "blue", [
    actor("nora", -4.2, -5.0, yaw=0, talk=[t, W("color")],
          faces=[face(0, "neutralTalk"), wface(W("every"), "happyArcs")],
          clips=[held("walk"), clip("handUpQuick", W("night"))], to=[-4.2, -2.2]),
    ], wide(-1.5, -12.0, side=8.5, dist=29.0, h=9.5, ty=4.2, pushf=0.14),
    crowds=talkers([-8.6, -34, -1.2, -14], [-8.6, -52, 1.5, -34], walk=0.55, fire=16, water=12),
    sfx=[{"type": "whoosh_air", "at": 0}, FIRE]))

# ================================================================ 02. "You see, I paint them." (1.84 - 3.66 s)
t = W("you", "see")
shots.append(shot("02_paint", t, "blue", [
    actor("nora", -4.2, -3.5, yaw=10, talk=[t, W("them")],
          faces=[face(0, "neutralTalk"), wface(W("paint"), "smug")],
          clips=[clip("handUpQuick", W("paint"))]),
    ], med(-4.2, -3.5, side=5.6, dist=12.0, h=4.4, ty=3.9, pushf=0.18),
    crowds=talkers([-8.6, -32, -1.4, -11], None, walk=0.5, fire=14),
    sfx=[{"type": "pop_soft", "word": W("paint")}, FIRE]))

# ================================================================ 03. "Blue nights are calm." (3.66 - 4.90 s)
t = W("blue", "nights")
shots.append(shot("03_blue", t, "blue", [
    actor("nora", -4.2, -3.2, yaw=8, talk=[t, W("calm")],
          faces=[face(0, "happyArcs")], look=[0.01, -0.04]),
    ], wide(-1.5, -11.0, side=7.0, dist=25.0, h=5.6, ty=5.6, pushf=0.12),
    crowds=talkers([-8.6, -36, 1.5, -13], None, walk=0.35, speed=0.15, fire=18),
    sfx=[{"type": "pop_soft_in", "at": 0}, FIRE]))

# ================================================================ 04. "Red nights are loud." (4.90 - 6.38 s)
t = W("red", "nights")
shots.append(shot("04_red", t, "red", [
    actor("nora", -4.2, -4.0, yaw=5, talk=[t, W("loud")],
          faces=[face(0, "bigHappy"), wface(W("loud"), "laugh")],
          clips=[clip("armsUp", W("nights"))]),
    ], whip([-3.4, 4.5, 6.2], [-4.2, 4.2, -4.0], 8, to_pos=toward([-3.4, 4.5, 6.2], [-4.2, 4.2, -4.0], 0.14)),
    crowds=talkers([-8.8, -30, -1.0, -11], [-8.8, -40, 1.5, -30], mood="cheer", walk=0.35, speed=0.22, fire=20, water=12, cheer=0.5),
    vfx=[EMBERS((-2, 12, -14), n=200, size=0.16, hot="#ffd9a0", cool="#ff5a2c")],
    sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "pop_c", "word": W("loud")}, FIRE]))

# ================================================================ 05. "Gold nights are for wishes." (6.38 - 7.88 s)
t = W("gold", "nights")
shots.append(shot("05_gold", t, "gold", [
    actor("nora", -4.2, -4.6, yaw=10, talk=[t, W("wishes")],
          faces=[face(0, "happyArcs"), wface(W("wishes"), "bigHappy")],
          clips=[clip("castUpBoth", W("for"))]),
    ], push([-0.5, 1.9, 6.0], [-0.9, 2.5, 4.6], [-3.6, 5.4, -6.2]),
    crowds=talkers([-8.6, -34, 1.5, -12], None, walk=0.15, speed=0.12, fire=16),
    vfx=[EMBERS((-2, 13, -14), n=280, size=0.17, hot="#fff0b0", cool="#ffb040", box=(46, 30, 46))],
    sfx=[{"type": "bell_pop", "word": W("wishes")}, FIRE]))

# ================================================================ 06. "I'm Nora." (7.88 - 8.84 s)
t = W("i'm", "nora")
shots.append(shot("06_nora", t, "blue", [
    actor("nora", -4.2, -3.2, yaw=8, talk=[t, W("nora")],
          faces=[face(0, "neutralTalk"), wface(W("nora"), "bigHappy")],
          clips=[clip("wave", W("nora"))]),
    ], close(-4.2, -3.2, side=1.8, dist=7.9, h=5.05, ty=4.9, pushf=0.06),
    crowds=talkers([-8.6, -30, -1.4, -10], None, walk=0.4, fire=10),
    vfx=[EMBERS((-3, 10, -12), n=90, size=0.15, hot="#ffe6b0", cool="#ffb060")],
    sfx=[{"type": "pop_soft", "word": W("nora")}, FIRE]))

# ================================================================ 07. "Every evening, I climb the old clock tower" (8.84 - 11.14 s)
t = W("every", "evening")
shots.append(shot("07_climb", t, "blue", [
    actor("nora", 2.4, -27.8, faces=[face(0, "neutralTalk"), wface(W("clock"), "happyArcs")],
          clips=[held("walk")], talk=[t, W("tower")], to=[2.4, -33.8]),
    ], {"fov": 47, "keys": [
        {"u": 0, "pos": [4.8, 1.5, -14.2], "target": [1.5, 6.4, -33.0]},
        {"u": 1, "pos": [4.1, 2.0, -19.5], "target": [2.5, 14.0, -44.0], "ease": "easeInOutSine"}]},
    crowds=talkers([-8.6, -31, -2.6, -16], None, walk=0.4, fire=8),
    sfx=[{"type": "transition", "at": 0}, FIRE]))

# ================================================================ 08. "with my jars of color." (11.14 - 12.38 s)
t = W("with", "my")
shots.append(shot("08_jars", t, "blue", [
    actor("nora", 2.0, -34.6, yaw=8, talk=[t, W("color")],
          faces=[face(0, "happyArcs"), wface(W("jars"), "bigHappy")],
          clips=[clip("handUpQuick", W("jars"))], look=[-0.02, 0.03]),
    ], push([5.8, 4.4, -24.4], [5.1, 4.2, -26.2], [2.0, 3.8, -34.4]),
    vfx=[props(*JARS()), EMBERS((-2, 10, -14), n=80, size=0.15, hot="#ffe6b0", cool="#ffb060")],
    sfx=[{"type": "pop_b", "word": W("jars")}, FIRE]))

# ================================================================ 09. "The town watches from below." (12.38 - 14.26 s)
t = W("the", "town", "watches")
shots.append(shot("09_below", t, "blue", [], push([4.2, 19.5, 3.0], [3.6, 17.4, 1.0], [-3.0, 1.5, -14.0]),
    crowds=talkers([-8.6, -34, 1.5, -9], [-8.6, -44, 1.5, -34], walk=0.2, speed=0.12, fire=26, water=18),
    shadow={"focus": [-2, 0, -14], "extent": 44},
    sfx=[{"type": "pop_soft", "at": 0}, FIRE]))

# ================================================================ 10. "They trust me with the sky." (14.26 - 16.14 s)
t = W("they", "trust")
shots.append(shot("10_trust", t, "blue", [
    actor("nora", -4.2, -4.0, yaw=10, talk=[t, W("sky")],
          faces=[face(0, "neutralTalk"), wface(W("trust"), "happyArcs"), wface(W("sky"), "bigHappy")],
          clips=[clip("pointUp", W("sky"))]),
    ], push([-1.0, 2.2, 5.4], [-1.5, 2.8, 4.2], [-4.2, 5.2, -4.0]),
    crowds=talkers([-8.6, -28, -1.4, -10], None, walk=0.3, speed=0.15, fire=12),
    vfx=[EMBERS((-3, 11, -12), n=90, size=0.15, hot="#ffe6b0", cool="#ffb060")],
    sfx=[{"type": "pop_soft_in", "word": W("sky")}, FIRE]))

# ================================================================ 11. "I've never let them down." (16.14 - 17.40 s)
t = W("i've", "never")
shots.append(shot("11_never", t, "blue", [
    actor("nora", -4.0, -5.0, yaw=12, talk=[t, W("down")],
          faces=[face(0, "happyArcs"), wface(W("down"), "dotSmile")],
          clips=[clip("shrugOut", W("never"))]),
    ], push([7.0, 6.2, 9.0], [5.6, 5.8, 7.2], [-2.5, 4.2, -6.0]),
    crowds=talkers([-8.6, -36, 1.5, -11], [-8.6, -48, 1.5, -36], walk=0.3, speed=0.16, fire=22, water=12),
    vfx=[EMBERS((-2, 11, -14), n=110, size=0.15, hot="#ffe6b0", cool="#ffb060")],
    sfx=[{"type": "pop_soft", "word": W("never")}, FIRE]))

# ================================================================ 12. "Not once. In all my years." (17.40 - 19.80 s)
t = W("not", "once")
shots.append(shot("12_once", t, "blue", [
    actor("nora", -4.2, -3.4, yaw=8, talk=[t, W("years")],
          faces=[face(0, "smug"), wface(W("once"), "happyArcs"), wface(W("my"), "dotSmile")],
          clips=[clip("handUpQuick", W("once"))]),
    ], close(-4.2, -3.4, side=1.7, dist=7.9, h=4.9, ty=4.7, pushf=0.075),
    crowds=talkers([-8.6, -30, -1.4, -10], None, walk=0.35, fire=10),
    vfx=[EMBERS((-3, 10, -12), n=90, size=0.15, hot="#ffe6b0", cool="#ffb060")],
    sfx=[{"type": "bell_pop", "word": W("once")}, FIRE]))

# ================================================================ 13. "Then one night," (19.80 - 21.22 s)  -- the turn
t = W("then", "one")
shots.append(shot("13_then", t, "blue", [
    actor("nora", -4.2, -3.0, yaw=8, talk=[t, W("night")],
          faces=[face(0, "neutralTalk"), wface(W("night"), "worried")], look=[0.02, -0.05]),
    ], whip([7.0, 6.6, 19.0], [-1.5, 4.4, -11.0], -9, to_pos=[5.6, 6.2, 16.6]),
    crowds=talkers([-8.6, -34, 1.5, -13], [-8.6, -48, 1.5, -34], walk=0.45, fire=16, water=10),
    sfx=[{"type": "transition", "at": 0}, FIRE]))

# ================================================================ 14. "the colors stop. The sky turns grey." (21.22 - 23.96 s)
t = W("the", "colors")
shots.append(shot("14_stop", t, "grey", [
    actor("nora", -4.2, -3.2, yaw=10, talk=[t, W("grey")],
          faces=[face(0, "worried"), wface(W("sky"), "worried"), wface(W("grey"), "hollowShock")],
          clips=[clip("shrugOut", W("colors"))], look=[0.02, -0.04]),
    ], {"fov": 47, "keys": [
        {"u": 0, "pos": [3.0, 5.2, 11.0], "target": [-2.5, 4.6, -10.0]},
        {"u": 0.45, "pos": [5.0, 6.4, 16.5], "target": [-2.5, 4.6, -10.0], "ease": "easeOutQuad"},
        {"u": 1, "pos": [5.6, 6.7, 18.0], "target": [-2.5, 4.6, -10.0], "ease": "linear"}]},
    crowds=talkers([-8.6, -36, 1.5, -9], [-8.6, -50, 1.5, -36], mood="stunned", walk=0.05, speed=0.1, fire=18, water=14),
    sfx=[{"type": "whoosh_short", "at": 0}, {"type": "pop_soft_in", "word": W("sky")}]))

# ================================================================ 15. "Not sad grey. Empty grey." (23.96 - 26.18 s)
t = W("not", "sad")
shots.append(shot("15_empty", t, "grey", [
    actor("nora", -4.2, -3.2, yaw=8, talk=[t, W("grey")],
          faces=[face(0, "worried"), wface(W("empty"), "hollowShock")], look=[0.01, -0.03]),
    ], close(-4.2, -3.2, side=1.7, dist=8.0, h=5.0, ty=4.8, pushf=0.07),
    crowds=talkers([-8.6, -28, -1.4, -10], None, mood="stunned", walk=0.04, speed=0.1, fire=8),
    sfx=[{"type": "pop_soft_in", "word": W("empty")}]))

# ================================================================ 16. "Like someone erased the palette." (26.18 - 27.46 s)
t = W("like", "someone")
shots.append(shot("16_erased", t, "grey", [
    actor("nora", -4.2, -3.2, yaw=8, faces=[face(0, "worried")], look=[0.01, -0.05]),
    ], push([-1.0, 2.4, 9.0], [-0.4, 2.9, 7.0], [0.5, 8.5, -26.0]),
    crowds=talkers([-8.6, -36, 1.5, -9], [-8.6, -50, 1.5, -36], mood="stunned", walk=0.04, speed=0.1, fire=18, water=14),
    sfx=[{"type": "click", "at": 0}]))

# ================================================================ 17. "The town goes quiet." (27.46 - 28.98 s)
t = W("the", "town", "goes")
shots.append(shot("17_quiet", t, "grey", [], push([3.8, 18.5, 2.0], [3.4, 17.0, 0.0], [-3.0, 1.5, -14.0]),
    crowds=talkers([-8.6, -34, 1.5, -9], [-8.6, -46, 1.5, -34], mood="stunned", walk=0.0, fire=26, water=18),
    shadow={"focus": [-2, 0, -14], "extent": 44},
    sfx=[{"type": "pop_soft", "at": 0}]))

# ================================================================ 18. "No music." (28.98 - 30.30 s)
t = W("no", "music")
shots.append(shot("18_nomusic", t, "grey", [
    actor("nora", -4.2, -3.2, yaw=8, talk=[t, W("music")],
          faces=[face(0, "hollowShock"), wface(W("music"), "worried")]),
    ], med(-4.2, -3.2, side=5.6, dist=12.0, h=4.4, ty=3.9, pushf=0.15),
    crowds=talkers([-8.6, -30, -1.4, -10], None, mood="stunned", walk=0.0, fire=12),
    sfx=[{"type": "whoosh_short", "at": 0}]))

# ================================================================ boundary shot (starts at 30.30 s; the rest of the story is written after approval)
t = W("no", "laughter")
shots.append(shot("19_nolaughter", t, "grey", [
    actor("nora", -4.2, -3.2, yaw=8, faces=[face(0, "worried")], look=[0.02, 0.0]),
    ], wide(-1.5, -11.0, side=7.0, dist=25.0, h=6.0, ty=4.6, pushf=0.12),
    crowds=talkers([-8.6, -36, 1.5, -11], None, mood="stunned", walk=0.0, fire=20),
    sfx=[{"type": "pop_soft_in", "at": 0}]))

story = {"audio": "audio/nora-paints-the-night.wav", "names": ["Nora"], "sfx": [], "endHoldFrames": 32,
         "width": 720, "height": 960, "shots": shots}
(HERE / "story.json").write_text(json.dumps(story, indent=1) + "\n", encoding="utf-8")
print(f"{len(shots)} shots, {len(WORDS)} words -> {HERE / 'story.json'}")
