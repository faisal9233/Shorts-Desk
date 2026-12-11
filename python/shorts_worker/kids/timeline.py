"""Turn a Hindi story into a frame-exact timeline from the real narration lengths.

The desk only writes the story. This module speaks every line, measures it, and
then places scenes, lines, character moves, gestures, sounds, and subtitles on one
clock. Nothing here needs Blender, so the whole plan is unit-testable.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

FPS = 24
WIDTH = 1920
HEIGHT = 1080
TITLE_SECONDS = 5.0
END_SECONDS = 6.0
SCENE_LEAD_SECONDS = 1.6
SCENE_TAIL_SECONDS = 1.0
LINE_GAP_SECONDS = 0.5
MIN_SECONDS = 300.0
MAX_SECONDS = 600.0

CAST = ("bunny", "pip", "momo", "lulu")
FEMININE = {"lulu"}
HINDI_NAMES = {"bunny": "बनी", "pip": "पिप", "momo": "मोमो", "lulu": "लूलू", "tree": "जादुई पेड़"}

MARKS = {
    "offLeft": (-7.5, 0.2),
    "left": (-2.4, 0.1),
    "centerLeft": (-1.2, 0.1),
    "center": (0.0, 0.1),
    "centerRight": (1.2, 0.1),
    "right": (2.4, 0.1),
    "offRight": (7.5, 0.2),
    "back": (0.3, -1.7),
    "tree": (0.0, -1.2),
}
FORMATION = {"bunny": (-0.7, 0.15), "pip": (0.35, 0.35), "momo": (1.6, -0.1), "lulu": (-1.95, 0.3)}
SPEED = {"walk": 1.15, "run": 2.7, "hop": 1.5, "fly": 2.3}
GESTURE_SECONDS = {"wave": 1.6, "nod": 0.9, "jump": 0.9, "point": 1.4, "cheer": 1.4, "shake": 1.0, "think": 1.8, "clap": 1.2, "bow": 1.2}
DEVANAGARI = re.compile(r"[ऀ-ॿ]")


def mark_position(who: str, mark: str | None, current: tuple[float, float] | None = None) -> tuple[float, float]:
    if mark in (None, ""):
        return current if current is not None else FORMATION.get(who, (0.0, 0.0))
    if mark == "formation":
        return FORMATION.get(who, (0.0, 0.0))
    if mark not in MARKS:
        raise RuntimeError(f"Unknown stage mark {mark}.")
    x, y = MARKS[mark]
    # Keep two friends on the same mark from standing inside each other.
    nudge = {"bunny": 0.0, "pip": 0.18, "momo": -0.12, "lulu": 0.1}.get(who, 0.0)
    return (x, y + nudge)


def validate_story(story: dict) -> None:
    scenes = story.get("scenes") or []
    if not scenes:
        raise RuntimeError("The story has no scenes.")
    if not DEVANAGARI.search(str(story.get("titleHi") or "")):
        raise RuntimeError("The story has no Hindi title.")
    for scene in scenes:
        for line in scene.get("lines") or []:
            if not DEVANAGARI.search(str(line.get("text") or "")):
                raise RuntimeError("A story line is not Hindi. Nothing was narrated.")
            speaker = line.get("speaker")
            if speaker not in ("narrator", "tree") and speaker not in (scene.get("cast") or []):
                raise RuntimeError(f"{speaker} speaks in a scene they are not in.")


def build_timeline(episode: dict, durations: list[float], fps: int = FPS) -> dict:
    """Place everything on one clock. `durations` holds the measured length of every line, in story order."""
    story = episode["story"]
    validate_story(story)
    lines_total = sum(len(scene["lines"]) for scene in story["scenes"])
    if len(durations) != lines_total:
        raise RuntimeError(f"{len(durations)} narration clips were measured for {lines_total} lines.")
    cursor = 0.0
    line_index = 0
    scenes_out = []
    tracks = {who: {"segments": [], "sits": [], "gestures": [], "speaking": [], "looks": [], "emotions": [], "present": []} for who in CAST}
    events = []
    for scene_index, scene in enumerate(story["scenes"]):
        start = cursor
        cursor += SCENE_LEAD_SECONDS + (TITLE_SECONDS if scene_index == 0 else 0.0)
        cast = [who for who in scene.get("cast") or [] if who in CAST]
        position = {who: mark_position(who, (scene.get("marks") or {}).get(who, "formation")) for who in cast}
        sitting = {who: False for who in cast}
        busy = {who: start for who in cast}
        for who in cast:
            tracks[who]["segments"].append({"t0": start, "t1": start, "from": list(position[who]), "to": list(position[who]), "action": "place"})
        lines_out = []
        for line in scene["lines"]:
            seconds = float(durations[line_index])
            if seconds <= 0:
                raise RuntimeError("A narration clip has no length.")
            line_start = cursor
            line_end = line_start + seconds
            speaker = line["speaker"]
            entry = {
                "index": line_index,
                "speaker": speaker,
                "text": line["text"],
                "emotion": line.get("emotion") or "calm",
                "start": round(line_start, 4),
                "end": round(line_end, 4),
            }
            for key in ("gesture", "look", "focus", "sfx"):
                if line.get(key):
                    entry[key] = line[key]
            # Moves start with the line. A friend who is still moving finishes first.
            for move_number, move in enumerate(line.get("moves") or []):
                who_list = cast if move.get("who") == "all" else [move.get("who")]
                for order, who in enumerate(who_list):
                    if who not in cast:
                        continue
                    action = move.get("action") or "walk"
                    if who == "pip" and action in ("walk", "run", "hop"):
                        action = "fly"
                    if who != "pip" and action == "fly":
                        action = "hop"
                    stagger = order * 0.28 if move.get("who") == "all" else move_number * 0.15
                    t0 = max(line_start + 0.15 + stagger, busy[who])
                    if action in ("sit", "stand"):
                        sitting[who] = action == "sit"
                        tracks[who]["sits"].append({"t": round(t0, 4), "sit": sitting[who]})
                        busy[who] = t0 + 0.6
                        continue
                    if action == "turn":
                        continue
                    target = mark_position(who, move.get("to"), position[who])
                    distance = math.dist(position[who], target)
                    if distance < 0.01:
                        continue
                    if sitting[who]:
                        sitting[who] = False
                        tracks[who]["sits"].append({"t": round(t0, 4), "sit": False})
                        t0 += 0.5
                    seconds_needed = max(0.7, distance / SPEED[action])
                    tracks[who]["segments"].append(
                        {"t0": round(t0, 4), "t1": round(t0 + seconds_needed, 4), "from": list(position[who]), "to": list(target), "action": action}
                    )
                    if action == "fly":
                        events.append({"time": round(t0, 4), "kind": "whoosh"})
                    position[who] = target
                    busy[who] = t0 + seconds_needed
            if speaker in cast:
                tracks[speaker]["speaking"].append([round(line_start, 4), round(line_end, 4)])
            gesture = line.get("gesture")
            actor = speaker if speaker in cast else (line.get("focus") if line.get("focus") in cast else None)
            if gesture and actor:
                tracks[actor]["gestures"].append({"t": round(line_start + 0.2, 4), "seconds": GESTURE_SECONDS.get(gesture, 1.2), "kind": gesture})
                if gesture in ("jump", "cheer", "clap"):
                    events.append({"time": round(line_start + 0.35, 4), "kind": "pop" if gesture != "clap" else "clap"})
            for who in cast:
                if who == speaker:
                    target = line.get("look") or _nearest(who, position, cast) or "camera"
                elif speaker in cast or speaker == "tree":
                    target = speaker
                else:
                    target = line.get("focus") if line.get("focus") not in (None, who) else "camera"
                tracks[who]["looks"].append({"t": round(line_start, 4), "target": target})
                emotion = entry["emotion"] if (who == speaker or speaker == "narrator") else _listener_emotion(entry["emotion"])
                tracks[who]["emotions"].append({"t": round(line_start, 4), "emotion": emotion})
            if line.get("sfx"):
                events.append({"time": round(line_start + 0.3, 4), "kind": line["sfx"]})
            lines_out.append(entry)
            cursor = line_end + LINE_GAP_SECONDS
            line_index += 1
        cursor += SCENE_TAIL_SECONDS - LINE_GAP_SECONDS
        latest_move = max([busy[who] for who in cast] or [cursor])
        if latest_move + 0.4 > cursor:
            cursor = latest_move + 0.4
        if scene_index == len(story["scenes"]) - 1:
            cursor += END_SECONDS
        for who in cast:
            tracks[who]["present"].append([round(start, 4), round(cursor, 4)])
        scene_out = {
            "index": scene_index,
            "id": scene["id"],
            "place": scene["place"],
            "time": scene.get("time") or "day",
            "mood": scene.get("mood") or "gentle",
            "weather": scene.get("weather") or "clear",
            "tree": scene.get("tree") or ("glowing" if scene["place"] == "magic_tree" else None),
            "cast": cast,
            "start": round(start, 4),
            "end": round(cursor, 4),
            "lines": lines_out,
        }
        scene_out["treeGlow"] = _tree_glow(scene_out)
        scenes_out.append(scene_out)
    total = cursor
    frames = int(math.ceil(total * fps))
    total = frames / fps
    scenes_out[-1]["end"] = round(total, 4)
    for scene_out in scenes_out:
        scene_out["startFrame"] = int(round(scene_out["start"] * fps)) + 1
        scene_out["endFrame"] = int(round(scene_out["end"] * fps))
    scenes_out[-1]["endFrame"] = frames
    return {
        "version": 1,
        "engine": "studio",
        "id": episode["id"],
        "title": story.get("titleEn") or episode.get("title"),
        "titleHi": story["titleHi"],
        "moralHi": story.get("moralHi") or "",
        "storyId": story.get("id"),
        "language": "hi",
        "width": WIDTH,
        "height": HEIGHT,
        "fps": fps,
        "frames": frames,
        "seconds": round(total, 4),
        "upload": False,
        "titleCard": {"start": 0.0, "end": TITLE_SECONDS},
        "endCard": {"start": round(total - END_SECONDS, 4), "end": round(total, 4)},
        "scenes": scenes_out,
        "tracks": tracks,
        "events": sorted(events, key=lambda item: item["time"]),
    }


def _nearest(who: str, position: dict, cast: list[str]) -> str | None:
    others = [other for other in cast if other != who]
    if not others:
        return None
    return min(others, key=lambda other: math.dist(position[who], position[other]))


def _listener_emotion(emotion: str) -> str:
    return {"scared": "worried", "excited": "happy", "proud": "happy", "sad": "sad", "surprised": "surprised", "worried": "worried"}.get(emotion, "calm")


def _tree_glow(scene: dict) -> list[list[float]]:
    """Glow keys for the magical tree: [time, 0..1]."""
    if scene["place"] != "magic_tree":
        return []
    start, end = scene["start"], scene["end"]
    state = scene.get("tree") or "glowing"
    if state == "dull":
        return [[start, 0.08], [end, 0.08]]
    if state == "glowing":
        return [[start, 1.0], [end, 1.0]]
    lines = scene["lines"]
    begin = next((line["start"] for line in lines if line.get("sfx") == "chime"), start + (end - start) * 0.25)
    finish = next((line["end"] for line in lines if line.get("sfx") == "sparkle" and line["start"] >= begin), start + (end - start) * 0.7)
    return [[start, 0.08], [round(begin, 4), 0.1], [round(max(finish, begin + 1.0), 4), 1.0], [end, 1.0]]


def check_bounds(timeline: dict) -> None:
    seconds = float(timeline["seconds"])
    if seconds < MIN_SECONDS:
        raise RuntimeError(f"The narrated story is {seconds:.1f} seconds. Episodes need at least five minutes of real story, so it was not padded.")
    if seconds > MAX_SECONDS:
        raise RuntimeError(f"The narrated story is {seconds:.1f} seconds. Episodes stay under ten minutes.")


# ---------------------------------------------------------------- subtitles


def _clock(seconds: float, sep: str = ",") -> str:
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}{sep}{millis:03d}"


def _ass_clock(seconds: float) -> str:
    centis = int(round(seconds * 100))
    hours, centis = divmod(centis, 360_000)
    minutes, centis = divmod(centis, 6000)
    secs, centis = divmod(centis, 100)
    return f"{hours:d}:{minutes:02d}:{secs:02d}.{centis:02d}"


def wrap_hindi(text: str, width: int = 44) -> list[str]:
    words = text.split()
    rows: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if len(trial) > width and current:
            rows.append(current)
            current = word
        else:
            current = trial
    if current:
        rows.append(current)
    if len(rows) > 2:
        half = math.ceil(len(words) / 2)
        rows = [" ".join(words[:half]), " ".join(words[half:])]
    return rows


def subtitle_cues(timeline: dict) -> list[dict]:
    cues = []
    for scene in timeline["scenes"]:
        for line in scene["lines"]:
            name = HINDI_NAMES.get(line["speaker"]) if line["speaker"] != "narrator" else None
            cues.append({"start": line["start"], "end": line["end"] + 0.2, "speaker": line["speaker"], "name": name, "rows": wrap_hindi(line["text"])})
    for earlier, later in zip(cues, cues[1:]):
        if earlier["end"] > later["start"] - 0.04:
            earlier["end"] = later["start"] - 0.04
    return cues


def to_srt(timeline: dict) -> str:
    blocks = []
    for number, cue in enumerate(subtitle_cues(timeline), start=1):
        rows = list(cue["rows"])
        if cue["name"]:
            rows[0] = f"{cue['name']}: {rows[0]}"
        blocks.append(f"{number}\n{_clock(cue['start'])} --> {_clock(cue['end'])}\n" + "\n".join(rows) + "\n")
    return "\n".join(blocks)


SPEAKER_COLOURS = {  # ASS colours are &HBBGGRR
    "bunny": "&H6E9BFF&",
    "pip": "&H33D6FF&",
    "momo": "&HE6E6E6&",
    "lulu": "&HC7A8FF&",
    "tree": "&H66E0A0&",
}


def to_ass(timeline: dict, font: str) -> str:
    def esc(text: str) -> str:
        return text.replace("{", "(").replace("}", ")")

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {WIDTH}
PlayResY: {HEIGHT}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Line,{font},54,&H00FFFFFF,&H00FFFFFF,&H00301A10,&H96000000,1,0,0,0,100,100,0,0,1,3.2,1.4,2,120,120,64,1
Style: Title,{font},104,&H00FFFFFF,&H00FFFFFF,&H00602010,&H96000000,1,0,0,0,100,100,0,0,1,5,2,5,80,80,0,1
Style: Sub,{font},50,&H0066E6FF,&H0066E6FF,&H00301A10,&H96000000,1,0,0,0,100,100,0,0,1,3,1,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    title = timeline["titleCard"]
    events.append(
        f"Dialogue: 1,{_ass_clock(title['start'] + 0.3)},{_ass_clock(title['end'] - 0.2)},Title,,0,0,0,,{{\\fad(500,500)\\pos({WIDTH // 2},{HEIGHT // 2 - 40})}}{esc(timeline['titleHi'])}"
    )
    if timeline.get("title"):
        events.append(
            f"Dialogue: 1,{_ass_clock(title['start'] + 0.8)},{_ass_clock(title['end'] - 0.2)},Sub,,0,0,0,,{{\\fad(500,500)\\pos({WIDTH // 2},{HEIGHT // 2 + 70})}}{esc(str(timeline['title']))}"
        )
    for cue in subtitle_cues(timeline):
        rows = [esc(row) for row in cue["rows"]]
        if cue["name"]:
            colour = SPEAKER_COLOURS.get(cue["speaker"], "&HFFFFFF&")
            rows[0] = f"{{\\c{colour}}}{esc(cue['name'])}:{{\\c&HFFFFFF&}} {rows[0]}"
        events.append(f"Dialogue: 0,{_ass_clock(cue['start'])},{_ass_clock(cue['end'])},Line,,0,0,0,,{{\\fad(120,120)}}" + "\\N".join(rows))
    end = timeline["endCard"]
    if timeline.get("moralHi"):
        events.append(
            f"Dialogue: 1,{_ass_clock(end['start'] + 0.4)},{_ass_clock(end['end'] - 0.1)},Sub,,0,0,0,,{{\\fad(600,400)\\pos({WIDTH // 2},{HEIGHT // 2 - 60})}}सीख: {esc(timeline['moralHi'])}"
        )
    events.append(
        f"Dialogue: 1,{_ass_clock(end['start'] + 1.2)},{_ass_clock(end['end'] - 0.1)},Title,,0,0,0,,{{\\fad(600,400)\\pos({WIDTH // 2},{HEIGHT // 2 + 60})}}समाप्त"
    )
    return header + "\n".join(events) + "\n"


def subtitle_font() -> str:
    import sys

    return "Nirmala UI" if sys.platform.startswith("win") else "Noto Sans Devanagari"


# ---------------------------------------------------------------- narration


def story_lines(episode: dict) -> list[dict]:
    return [line for scene in episode["story"]["scenes"] for line in scene["lines"]]


def narrate(episode: dict, folder: Path, plan=None, progress=None) -> dict:
    """Speak every line into folder/voice, measure it, and build the timeline and subtitles."""
    from shorts_worker.kids import hindi_voice
    from shorts_worker.kids.visemes import schedule

    folder = Path(folder)
    voice_dir = folder / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    plan = plan or hindi_voice.plan_voices()
    lines = story_lines(episode)
    durations: list[float] = []
    clips: list[str] = []
    for index, line in enumerate(lines):
        clip = voice_dir / f"line-{index + 1:03d}.wav"
        meta = voice_dir / f"line-{index + 1:03d}.json"
        emotion = line.get("emotion") or "calm"
        signature = {"text": line["text"], "speaker": line["speaker"], "emotion": emotion, "engine": plan.engine, "models": plan.describe()["models"], "finish": hindi_voice.FINISH_VERSION}
        reuse = clip.is_file() and meta.is_file() and json.loads(meta.read_text(encoding="utf-8")).get("signature") == signature
        if not reuse:
            raw = voice_dir / f"raw-{index + 1:03d}.wav"
            hindi_voice.synthesize_raw(plan, line["speaker"], line["text"], raw, emotion)
            hindi_voice.finish_voice(raw, clip, line["speaker"])
            raw.unlink(missing_ok=True)
            meta.write_text(json.dumps({"signature": signature, "seconds": hindi_voice.wav_seconds(clip)}, ensure_ascii=False), encoding="utf-8")
        durations.append(hindi_voice.wav_seconds(clip))
        clips.append(str(clip.relative_to(folder)))
        if progress:
            progress(index + 1, len(lines))
    timeline = build_timeline(episode, durations)
    check_bounds(timeline)
    visemes: dict[str, list] = {}
    for scene in timeline["scenes"]:
        for line in scene["lines"]:
            if line["speaker"] == "narrator":
                continue
            phones = hindi_voice.phonemes(plan, line["text"], line["speaker"])
            visemes.setdefault(line["speaker"], []).extend(schedule(phones, line["start"], line["end"] - line["start"], timeline["fps"]))
    timeline["visemes"] = visemes
    timeline["voice"] = plan.describe()
    timeline["clips"] = clips
    (folder / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    (folder / "subtitles.srt").write_text(to_srt(timeline), encoding="utf-8")
    (folder / "subtitles.ass").write_text(to_ass(timeline, subtitle_font()), encoding="utf-8-sig")
    (folder / "narration.txt").write_text("\n".join(line["text"] for line in lines) + "\n", encoding="utf-8")
    return timeline
