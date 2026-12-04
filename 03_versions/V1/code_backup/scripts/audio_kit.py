"""
Audio Kit for GrowKaz Cutout Tales:
Uses real CC0/open-source SFX & BGM from assets/audio/ + ffmpeg mixing + voice ducking.
"""
import os, subprocess, shlex

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO_ROOT = os.path.abspath(os.path.join(HERE, "..", "assets", "audio"))

# Verified curated presets across sfx-kit, halloween-soundboard, SoundMonster, Meta-open-sound
PRESETS = {
    # ---- Background Music & Dark Ambience Loops ----
    "bgm_horror":      "halloween-soundboard/src/sounds/music/horror-ambience.mp3",
    "bgm_haunted":     "halloween-soundboard/src/sounds/music/haunted-house-ambience.mp3",
    "bgm_graveyard":   "halloween-soundboard/src/sounds/music/graveyard-at-night.mp3",
    "bgm_scary_loop":  "SoundMonster/Public domain/bg ambient scary sinister dramatic atmospheric loop.wav",
    "bgm_dramatic":    "SoundMonster/Public domain/bg music scary dramatic atmospheric ambient loop.wav",
    "bgm_wind":        "halloween-soundboard/src/sounds/music/howling-wind.mp3",
    "bgm_storm":       "halloween-soundboard/src/sounds/music/thunderstorm.mp3",
    "amb_night_forest":"Meta-open-sound/corpora/oculus-audio-pack/ogg/AMBForst_Night_LOOP_01.ogg",
    "amb_room":        "Meta-open-sound/corpora/oculus-audio-pack/ogg/AMBHome_RoomTone_LOOP_01.ogg",

    # ---- Horror & Mystery SFX ----
    "door_creak":      "halloween-soundboard/src/sounds/sfx/house/creaky-door-open.mp3",
    "door_slam":       "halloween-soundboard/src/sounds/sfx/house/heavy-door-shuts-reverb.mp3",
    "door_knock":      "halloween-soundboard/src/sounds/sfx/house/knocking-on-door.mp3",
    "footsteps":       "halloween-soundboard/src/sounds/sfx/house/creepy-footsteps.mp3",
    "floor_creak":     "halloween-soundboard/src/sounds/sfx/house/floorboard-creak.mp3",
    "heartbeat":       "halloween-soundboard/src/sounds/sfx/heartbeat-breath/heartbeat.mp3",
    "heartbeat_fast":  "halloween-soundboard/src/sounds/sfx/heartbeat-breath/fast-heartbeat.mp3",
    "gasp":            "halloween-soundboard/src/sounds/sfx/heartbeat-breath/gasp-2.mp3",
    "heavy_breath":    "halloween-soundboard/src/sounds/sfx/heartbeat-breath/heavy-breathing.mp3",
    "jumpscare":       "halloween-soundboard/src/sounds/sfx/stingers/jump-scare-hit.mp3",
    "sting":           "halloween-soundboard/src/sounds/sfx/stingers/horror-sting.mp3",
    "sting_violin":    "halloween-soundboard/src/sounds/sfx/stingers/violin-screech.mp3",
    "braam":           "halloween-soundboard/src/sounds/sfx/stingers/braam-2.mp3",
    "organ":           "halloween-soundboard/src/sounds/sfx/stingers/creepy-organ-chord.mp3",
    "thunder":         "halloween-soundboard/src/sounds/sfx/weather-bells/thunder-clap.mp3",
    "thunder_rumble":  "halloween-soundboard/src/sounds/sfx/weather-bells/big-thunder-rumble.mp3",
    "clock_tick":      "halloween-soundboard/src/sounds/sfx/weather-bells/grandfather-clock-ticking.mp3",
    "clock_12":        "halloween-soundboard/src/sounds/sfx/weather-bells/clock-striking-twelve.mp3",
    "bell_toll":       "halloween-soundboard/src/sounds/sfx/weather-bells/church-bell-toll.mp3",
    "owl":             "halloween-soundboard/src/sounds/sfx/animals/owl-hoot.mp3",
    "crows":           "halloween-soundboard/src/sounds/sfx/animals/creepy-crows-cawing.mp3",
    "ghost_voice":     "halloween-soundboard/src/sounds/sfx/voices/scary-voice.mp3",
    "whisper_come":    "halloween-soundboard/src/sounds/sfx/voices/come-to-me.mp3",

    # ---- Cinematic Cutout & UI SFX (CC0 sfx-kit) ----
    "whoosh":          "sfx-kit/sounds/whooshes/whoosh-fast-medium.wav",
    "whoosh_deep":     "halloween-soundboard/src/sounds/sfx/stingers/whoosh-deep-impact.mp3",
    "riser_2s":        "sfx-kit/sounds/risers-and-fallers/riser-2s-strong.wav",
    "riser_4s":        "sfx-kit/sounds/risers-and-fallers/riser-4s-strong.wav",
    "sub_drop":        "sfx-kit/sounds/booms-and-bass/bass-sub-drop-long.wav",
    "boom":            "sfx-kit/sounds/booms-and-bass/boom-hit-strong.wav",
    "slam":            "sfx-kit/sounds/cinematic-hits/cinematic-slam-big.wav",
    "hit_drum":        "sfx-kit/sounds/cinematic-hits/cinematic-drum-big.wav",
    "pop":             "sfx-kit/sounds/pops/pop-medium-in.wav",
    "appear":          "sfx-kit/sounds/appear-and-vanish/appear-materialise.wav",
    "swipe":           "sfx-kit/sounds/swipes/swipe-medium-soft.wav",
}

def resolve_audio(name_or_path):
    """Resolve a preset key, relative path under AUDIO_ROOT, or absolute file path."""
    if os.path.isfile(name_or_path):
        return name_or_path
    rel = PRESETS.get(name_or_path, name_or_path)
    cand = os.path.join(AUDIO_ROOT, rel)
    if os.path.isfile(cand):
        return cand
    matches = find_audio(name_or_path, limit=1)
    if matches:
        return matches[0]
    raise FileNotFoundError(f"Audio asset not found: {name_or_path}")

def find_audio(query, limit=15):
    """Search all installed audio packs by keyword (case-insensitive)."""
    q = query.lower().split()
    exts = {".wav", ".mp3", ".ogg", ".flac", ".m4a"}
    hits = []
    if not os.path.isdir(AUDIO_ROOT):
        return hits
    for root, _, files in os.walk(AUDIO_ROOT):
        for f in sorted(files):
            if os.path.splitext(f)[1].lower() not in exts:
                continue
            full = os.path.join(root, f)
            rel = os.path.relpath(full, AUDIO_ROOT).lower()
            if all(tok in rel for tok in q):
                hits.append(full)
                if len(hits) >= limit:
                    return hits
    return hits

class AudioTimeline:
    """Multi-track BGM + SFX + Voice-Over mixer powered by ffmpeg."""
    def __init__(self, dur):
        self.dur = float(dur)
        self.bgm_tracks = []
        self.sfx_events = []

    def add_bgm(self, preset_or_path, start=0.0, end=None, vol=0.22, fade_in=1.2, fade_out=1.8):
        path = resolve_audio(preset_or_path)
        t1 = self.dur if end is None else min(self.dur, float(end))
        self.bgm_tracks.append(dict(path=path, start=float(start), end=t1, vol=float(vol), fi=fade_in, fo=fade_out))

    def add_sfx(self, preset_or_path, t=0.0, vol=0.75, max_dur=None):
        path = resolve_audio(preset_or_path)
        self.sfx_events.append(dict(path=path, t=max(0.0, float(t)), vol=float(vol), max_dur=max_dur))

    def render(self, out_path, voice_path=None, duck_bgm=True, loudnorm=True):
        """Render final mixed audio (.wav or .m4a/.mp3) with optional voice-over sidechain ducking."""
        inputs = []
        filter_parts = []
        bgm_labels = []
        sfx_labels = []

        # 0: silent base bed to guarantee exact duration
        inputs += ["-f", "lavfi", "-t", f"{self.dur:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
        idx = 1

        for b in self.bgm_tracks:
            seg_d = max(0.2, b["end"] - b["start"])
            inputs += ["-stream_loop", "-1", "-t", f"{seg_d:.3f}", "-i", b["path"]]
            delay_ms = int(b["start"] * 1000)
            fade_out_st = max(0.0, seg_d - b["fo"])
            lbl = f"b{idx}"
            chain = (
                f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                f"volume={b['vol']:.3f},"
                f"afade=t=in:st=0:d={b['fi']:.2f},"
                f"afade=t=out:st={fade_out_st:.2f}:d={b['fo']:.2f},"
                f"adelay={delay_ms}|{delay_ms}[{lbl}]"
            )
            filter_parts.append(chain)
            bgm_labels.append(f"[{lbl}]")
            idx += 1

        for s in self.sfx_events:
            if s["t"] >= self.dur:
                continue
            if s["max_dur"]:
                inputs += ["-t", f"{s['max_dur']:.3f}", "-i", s["path"]]
            else:
                inputs += ["-i", s["path"]]
            delay_ms = int(s["t"] * 1000)
            lbl = f"s{idx}"
            chain = (
                f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                f"volume={s['vol']:.3f},"
                f"adelay={delay_ms}|{delay_ms}[{lbl}]"
            )
            filter_parts.append(chain)
            sfx_labels.append(f"[{lbl}]")
            idx += 1

        # Mix BGM bus
        if bgm_labels:
            filter_parts.append(
                f"[0:a]{''.join(bgm_labels)}amix=inputs={1+len(bgm_labels)}:normalize=0:duration=first[bgm_bus]"
            )
        else:
            filter_parts.append("[0:a]anull[bgm_bus]")

        # Mix SFX bus
        if sfx_labels:
            filter_parts.append(
                f"[0:a]{''.join(sfx_labels)}amix=inputs={1+len(sfx_labels)}:normalize=0:duration=first[sfx_bus]"
            )
        else:
            filter_parts.append("[0:a]anull[sfx_bus]")

        # Optional Voice-Over + sidechain ducking on BGM
        if voice_path:
            inputs += ["-i", voice_path]
            v_idx = idx
            filter_parts.append(f"[{v_idx}:a]aformat=sample_rates=44100:channel_layouts=stereo[voice_raw]")
            if duck_bgm and bgm_labels:
                filter_parts.append("[voice_raw]asplit=2[v_sc][v_mix]")
                filter_parts.append(
                    "[bgm_bus][v_sc]sidechaincompress=threshold=0.025:ratio=6:attack=40:release=350[bgm_ducked]"
                )
                mix_in = "[bgm_ducked][sfx_bus][v_mix]"
            else:
                mix_in = "[bgm_bus][sfx_bus][voice_raw]"
            filter_parts.append(f"{mix_in}amix=inputs=3:normalize=0:duration=first[pre_out]")
        else:
            filter_parts.append("[bgm_bus][sfx_bus]amix=inputs=2:normalize=0:duration=first[pre_out]")

        if loudnorm:
            filter_parts.append("[pre_out]loudnorm=I=-14:TP=-1.5:LRA=11[out]")
        else:
            filter_parts.append("[pre_out]alimiter=limit=0.95[out]")

        cmd = ["ffmpeg", "-y", "-v", "error"] + inputs + [
            "-filter_complex", ";".join(filter_parts),
            "-map", "[out]", "-t", f"{self.dur:.3f}", out_path
        ]
        subprocess.run(cmd, check=True)
        return out_path
