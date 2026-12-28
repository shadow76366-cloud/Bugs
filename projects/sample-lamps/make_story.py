#!/usr/bin/env python3
"""Builds projects/sample-lamps/story.json for the short test story "Streetlights Find The Lost".

Run from the repository root:  python projects/sample-lamps/make_story.py
Word cues are found by phrase from script.txt, so the cues stay right if the script changes.
A full-size story uses the same helpers at about 10 times the length; see skill/references/story-format.md.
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


# ---------- scenes (set, look, props: defined once) ----------
KITCHEN_LIGHTS = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.9},
                             "key": {"color": "#fff0dc", "intensity": 1.8, "from": [0.5, 0.8, 0.7], "shadow": True}}}
DAY_HAZE = {"fog": {"color": "#c4d2ec", "density": 0.0028}}

SC = {
    "dusk_street": dict(set="fireStreet", look="DUSK_MAGENTA", shadow={"focus": [-4, 0, -8], "extent": 46},
                        setParams={"houses": {"lit": 0.4}}),
    "dusk_lane": dict(set="fireStreet", look="DUSK_MAGENTA", shadow={"focus": [-4, 0, -8], "extent": 46},
                      setParams={"houses": {"lit": 0.5}}),
    "dark_lamp": dict(set="fireStreet", look="DUSK_MAGENTA", shadow={"focus": [-4, 0, -5], "extent": 36},
                      setParams={"flames": False, "houses": {"lit": 0.25}}),
    "plaza_day": dict(set="tabletPlaza", look="DAY_COOL", shadow={"focus": [0, 0, -8], "extent": 40}),
    "kitchen": dict(set="kitchen", look="INTERIOR_NEUTRAL", shadow={"focus": [-4, 3, -4], "extent": 26},
                    setParams={"chairs": []}, lookOverrides=KITCHEN_LIGHTS),
    "day_street": dict(set="fireStreet", look="DAY_SUN", shadow={"focus": [-4, 0, -8], "extent": 46},
                       setParams={"flames": False, "houses": {"lit": 0.3}}, lookOverrides=DAY_HAZE),
    "night_dark": dict(set="fireStreet", look="NIGHT_EMBER", shadow={"focus": [-4, 0, -10], "extent": 56},
                       setParams={"flames": False, "houses": {"lit": 0.05}}),
    "night_lit": dict(set="fireStreet", look="NIGHT_EMBER", shadow={"focus": [-4, 0, -10], "extent": 60},
                      setParams={"flames": True, "houses": {"lit": 0.85}}),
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
    """A gesture starting on the script word with this index."""
    return {"clip": name, "word": word}


def push(pos0, pos1, target, fov=47, ease="linear"):
    return {"fov": fov, "keys": [{"u": 0, "pos": pos0, "target": target},
                                 {"u": 1, "pos": pos1, "target": target, "ease": ease}]}


def crowd(palette, count, area, facing=0, **kw):
    c = {"palette": palette, "count": count, "area": area, "facing": facing}
    c.update(kw)
    return c


shots = []

# 1. The law. Wide dusk street; Tess walks toward us; the street is busy.
t = W("in", "this")
shots.append(shot("1_law", t, "dusk_street", [
    actor("tess", -4.5, -2.0, yaw=0, talk=[t, W("lost")], faces=[face(0, "neutralTalk"), wface(W("streetlights"), "bigHappy")],
          clips=[{"clip": "walk", "at": -100}, {"clip": "handUpQuick", "word": W("streetlights")}], to=[-4.5, -5.0]),
    ], push([1.5, 5.2, 14.5], [1.0, 5.0, 12.5], [-4.0, 4.0, -5.0]),
    crowds=[crowd("fire", 14, [-8.8, -26, -7.0, -11], facing=0, walk=0.5, walkDir=0, bothWays=True, speed=0.2)]))

# 2. How it works. Tess in a medium shot; Sam walks past a lit bowl in the background.
t = W("you", "see")
shots.append(shot("2_kids", t, "dusk_lane", [
    actor("tess", -4.5, -4.0, yaw=10, talk=[t, W("lane")], faces=[face(0, "neutralTalk"), wface(W("lost", "kids"), "smug")],
          clips=[{"clip": "handUpQuick", "word": W("light")}]),
    actor("sam", -8.4, -14.0, yaw=180, faces=[face(0, "happyArcs")], clips=[{"clip": "walk", "at": -100}],
          to=[-8.4, -25.0]),
    ], push([1.4, 4.3, 7.6], [1.0, 4.3, 6.6], [-4.5, 4.0, -4.0]),
    crowds=[crowd("fire", 8, [-9.0, -30, -1.0, -18], facing=0, walk=0.4, walkDir=0, bothWays=True, speed=0.18)]))

# 3. The rule. Day, the plaza and the sign board.
t = W("and", "there's")
shots.append(shot("3_rule", t, "plaza_day", [
    actor("tess", 0.0, -2.0, yaw=0, talk=[t, W("pretend")],
          faces=[face(0, "neutralTalk"), wface(W("never"), "angryTalk")],
          clips=[clip("pointUp", W("never"))]),
    ], push([2.2, 4.4, 9.6], [1.8, 4.4, 8.4], [0.0, 3.9, -2.0]),
    sfx=[{"type": "transition", "at": 0}]))

# 4. The odd detail. Close-up on Tess.
t = W("but", "here's")
shots.append(shot("4_weird", t, "dusk_lane", [
    actor("tess", -4.2, -3.0, yaw=15, talk=[t, W("part")], faces=[face(0, "neutralTalk"), wface(W("weird"), "worried")],
          clips=[clip("shrugOut", W("weird"))]),
    ], push([-2.0, 4.7, 5.2], [-2.3, 4.7, 4.5], [-4.2, 4.6, -3.0]),
    sfx=[{"type": "whoosh_quick", "at": 0}, {"type": "pop_soft", "word": W("weird")}]))

# 5. Her lamp never turns on. Tess points at a dark bowl.
t = W("my", "lamp")
shots.append(shot("5_lamp", t, "dark_lamp", [
    actor("tess", -4.2, -3.0, yaw=15, talk=[t, W("on")], faces=[face(0, "worried"), wface(W("never"), "deadpan")],
          clips=[clip("pointUp", W("never")), {"clip": "handUpQuick", "word": W("turns")}]),
    ], push([0.2, 4.3, 7.8], [0.2, 4.3, 6.6], [-4.4, 3.9, -3.0]),
    sfx=[{"type": "click", "word": W("never")}]))

# 6. The narrator and Nana's saying. Kitchen, two-shot.
t = W("i'm", "tess")
shots.append(shot("6_nana", t, "kitchen", [
    actor("nana", -4.0, -3.0, yaw=40, talk=[W("nana"), W("asks")], faces=[face(0, "dotSmile")],
          clips=[clip("pointUp", W("light"))]),
    actor("tess", -3.2, -5.8, yaw=-70, talk=[t, W("tess")], faces=[face(0, "neutralTalk"), wface(W("waits"), "happyArcs")]),
    ], push([9.4, 4.5, 2.6], [8.3, 4.5, 2.1], [-3.4, 4.0, -3.7], fov=40)))

# 7. The cost. Day street, Tess alone in front of a walking crowd.
t = W("kids", "call")
shots.append(shot("7_cost", t, "day_street", [
    actor("tess", -4.4, -3.0, yaw=15, talk=[t, W("tess")], faces=[face(0, "worried"), wface(W("dark"), "deadpan")],
          clips=[clip("shrugOut", W("call"))]),
    ], push([0.6, 4.3, 9.0], [0.2, 4.3, 7.6], [-4.4, 3.9, -3.0]),
    crowds=[crowd("fire", 14, [-8.8, -24, -1.5, -9.5], facing=0, walk=0.35, walkDir=0, bothWays=True, speed=0.2)],
    sfx=[{"type": "pop_soft", "word": W("dark")}]))

# 8. The turn, part 1. Whip-in on the night street; Sam walks away into the dark.
t = W("then", "one")
shots.append(shot("8_turn_wide", t, "night_dark", [
    actor("tess", -4.2, -2.5, yaw=10, talk=[t, W("night")], faces=[face(0, "neutralTalk"), wface(W("night"), "worried")],
          clips=[clip("handUpQuick", t)]),
    actor("sam", -7.4, -13.0, yaw=180, faces=[face(0, "happyArcs")], clips=[{"clip": "walk", "at": -100}],
          to=[-7.4, -31.0]),
    ], {"fov": 47, "keys": [
        {"f": -1, "pos": [6.0, 5.6, 14.0], "target": [2.0, 4.0, -6.0]},
        {"f": 4, "pos": [2.0, 5.4, 13.5], "target": [-5.0, 4.0, -8.0], "ease": "easeOutCubic"},
        {"u": 1, "pos": [1.4, 5.2, 12.0], "target": [-5.0, 4.0, -8.0], "ease": "linear"}]},
    sfx=[{"type": "transition", "at": 0}]))

# 9. The turn, part 2. Close on Tess: Sam did not come home.
t = W("sam", "did", "not")
shots.append(shot("9_turn_close", t, "night_dark", [
    actor("tess", -4.2, -2.5, yaw=12, talk=[t, W("home")], faces=[face(0, "worried"), wface(W("come"), "hollowShock")],
          clips=[clip("handUpQuick", t)]),
    ], push([-1.8, 4.4, 7.4], [-2.0, 4.4, 6.6], [-4.2, 4.3, -2.5]),
    sfx=[{"type": "pop_soft_in", "word": W("come")}]))

# 10. The mayor tries. His lamp goes dark.
t = W("the", "mayor")
shots.append(shot("10_mayor", t, "night_dark", [
    actor("mayor", -6.0, -5.0, yaw=20, talk=[t, W("dark")], faces=[face(0, "neutralTalk"), wface(W("dark"), "blank")],
          clips=[clip("pointUp", W("tried"))]),
    ], push([-1.4, 4.3, 7.2], [-1.8, 4.3, 6.2], [-6.0, 4.0, -5.0]),
    crowds=[crowd("fire", 12, [-9.0, -24, -3.0, -12], facing=0, mood="worried", walk=0.3, walkDir=0, bothWays=True, speed=0.15)],
    sfx=[{"type": "click", "word": W("dark")}]))

# 11. The teacher tries. Her lamp goes dark.
t = W("my", "teacher")
shots.append(shot("11_teacher", t, "night_dark", [
    actor("teacher", -3.4, -6.0, yaw=-15, talk=[t, W("dark")], faces=[face(0, "neutralTalk"), wface(W("dark"), "blank")],
          clips=[clip("handUpQuick", W("tried"))]),
    ], push([-8.6, 4.4, 6.6], [-7.6, 4.4, 6.0], [-3.4, 4.0, -6.0]),
    crowds=[crowd("fire", 10, [-1.0, -24, 4.0, -12], facing=0, mood="worried", walk=0.3, walkDir=0, bothWays=True, speed=0.15)],
    sfx=[{"type": "click", "word": W("dark")}]))

# 12. The reframe. Close-up, embers drifting; the face changes when she understands.
t = W("that's", "when")
shots.append(shot("12_reframe", t, "night_dark", [
    actor("tess", -4.2, -3.0, yaw=15, talk=[t, W("ask")],
          faces=[face(0, "hollowShock"), wface(W("lamps"), "bigHappy")],
          clips=[clip("handUpQuick", W("lamps"))]),
    ], push([-2.0, 4.7, 5.2], [-2.3, 4.7, 4.5], [-4.2, 4.6, -3.0]),
    vfx=[{"type": "embers", "count": 140, "box": [30, 18, 30], "centre": [-4, 9, -12], "size": 0.15, "gain": 1.0}],
    sfx=[{"type": "bell_pop", "word": W("shine")}]))

# 13. The act. Tess runs out and shouts; a riser ends on this cut; the crowd starts to cheer.
t = W("i", "shouted")
shots.append(shot("13_shout", t, "night_lit", [
    actor("tess", -4.5, -8.5, talk=[t, W("lost")], faces=[face(0, "neutralTalk"), wface(W("lost"), "bigHappy")],
          clips=[{"clip": "runLeaning", "at": -100}], to=[-4.5, -2.0]),
    ], {"fov": 47, "keys": [
        {"u": 0, "pos": [-1.0, 4.4, 6.2], "target": [-4.5, 3.9, -7.5]},
        {"u": 1, "pos": [-1.0, 4.8, 10.2], "target": [-4.5, 3.9, -3.2], "ease": "linear"}]},
    crowds=[crowd("fire", 16, [-9.5, -24, 0.5, -11], facing=0, mood="cheer", cheer=0.5, walk=0.25, walkDir=0, bothWays=True, speed=0.2)],
    sfx=[{"type": "riser", "at": 0, "lead": 1.84}, {"type": "pop_b", "word": W("lost")}]))

# 14. Every lamp lit up. Wide street, all bowls burning, cheering crowd.
t = W("every", "lamp")
shots.append(shot("14_lamps_lit", t, "night_lit", [
    actor("tess", -4.5, -2.0, yaw=0, talk=[t, W("up")], faces=[face(0, "happyArcs")],
          clips=[clip("armsUp", W("lit"))]),
    actor("sam", -6.5, -13.5, yaw=15, faces=[face(0, "worried")], clips=[{"clip": "walk", "at": -100}], to=[-6.5, -9.5]),
    ], push([2.5, 6.4, 12.0], [2.0, 6.0, 10.6], [-4.0, 4.8, -8.0]),
    crowds=[crowd("fire", 40, [-12, -26, 2.5, -14.5], facing=0, mood="cheer", cheer=0.5, walk=0.2, walkDir=0, bothWays=True, speed=0.18)],
    vfx=[{"type": "embers", "count": 220, "box": [50, 24, 50], "centre": [-4, 10, -14], "size": 0.15, "gain": 1.1}],
    sfx=[{"type": "pop_c", "at": 0}, {"type": "crowd_cheer", "dur": "shot", "gain": -8}]))

# 15. And there was Sam. Sam waves in the lit street.
t = W("and", "there", "was", "sam")
shots.append(shot("15_sam", t, "night_lit", [
    actor("sam", -6.5, -9.5, yaw=20, faces=[face(0, "worried"), wface(W("sam"), "bigHappy")], clips=[clip("wave", W("sam"))]),
    actor("tess", -3.9, -4.2, yaw=-25, talk=[t, W("sam")], faces=[face(0, "happyArcs")]),
    ], push([0.9, 4.5, 5.4], [0.6, 4.5, 4.8], [-5.8, 4.3, -8.6]),
    crowds=[crowd("fire", 30, [-12, -24, 1.5, -13], facing=0, mood="cheer", cheer=0.4, walk=0.15, walkDir=0, bothWays=True, speed=0.15)],
    sfx=[{"type": "pop_soft_in", "word": W("sam")}]))

# 16. Coda, part 1. Tess, medium shot on the lit street.
t = W("now", "i")
shots.append(shot("16_coda", t, "night_lit", [
    actor("tess", -4.2, -3.2, yaw=15, talk=[t, W("night")],
          faces=[face(0, "neutralTalk"), wface(W("lost"), "smug"), wface(W("night"), "laugh")],
          clips=[clip("shrugOut", W("lost"))]),
    ], push([0.8, 4.3, 9.8], [0.4, 4.3, 8.4], [-4.2, 3.9, -3.2]),
    crowds=[crowd("fire", 14, [-9.0, -26, -1.5, -10.5], facing=0, mood="calm", walk=0.4, walkDir=0, bothWays=True, speed=0.2)],
    sfx=[{"type": "transition", "at": 0}, {"type": "pop_soft", "word": W("lost")}]))

# 17. Coda, part 2. Nana walks Tess home; the camera moves with them.
t = W("nana", "walks")
shots.append(shot("17_home", t, "night_lit", [
    actor("nana", -6.6, -11.0, yaw=0, faces=[face(0, "dotSmile")], clips=[{"clip": "walk", "at": -100}], to=[-6.6, -6.8]),
    actor("tess", -4.7, -11.0, yaw=0, talk=[t, W("home")], faces=[face(0, "neutralTalk"), wface(W("home"), "bigHappy")],
          clips=[{"clip": "walk", "at": -100}], to=[-4.7, -6.8]),
    ], {"fov": 47, "keys": [
        {"u": 0, "pos": [-1.0, 4.4, 8.0], "target": [-5.6, 3.9, -8.5]},
        {"u": 1, "pos": [-1.0, 4.6, 11.0], "target": [-5.6, 3.9, -4.6], "ease": "linear"}]},
    crowds=[crowd("fire", 12, [-10.5, -28, -0.5, -15], facing=0, mood="calm", walk=0.3, walkDir=0, bothWays=True, speed=0.18)],
    sfx=[{"type": "bell_pop", "word": W("home")}]))

story = {"audio": "audio/sample-lamps.wav", "names": ["Tess", "Nana", "Sam"], "sfx": [],
         "width": 720, "height": 960, "shots": shots}
(HERE / "story.json").write_text(json.dumps(story, indent=1) + "\n", encoding="utf-8")
print(f"{len(shots)} shots, {len(WORDS)} words -> {HERE / 'story.json'}")
