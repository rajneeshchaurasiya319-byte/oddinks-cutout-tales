---
name: "growkaz-cutout-tales"
description: "Make narrated 2D cutout/puppet-style story scenes (flat vector adult characters, layered dusk/horror sets, rim lighting, depth-of-field blur, dynamic camera cuts, expressive faces, pop-in tags, stamps, speech bubbles, Hindi Devanagari/Hinglish overlays) rendered to MP4 for Grow With Kaz and cinematic Hindi channels."
---

# GrowKaz Cutout Tales (v2 Cinematic Edition)

A code-driven 2D flat-vector **cutout / puppet animation** engine (Python + pycairo + Pillow + ffmpeg) for storybook explainers, Hindi horror/folklore ("Rules Horror"), true crime & mystery series, dark psychology, and cultural tales. Characters are layered rigs with expressive faces, rim lighting, and idle life, while camera cuts, depth-of-field blur, atmospheric lighting, and overlays carry the tension.

Use it when the user asks for a GrowKaz cutout scene, a "born as" story, a Hindi horror/mystery/rules-horror/folklore/true-crime episode, an Indian cultural scene, or to recreate the 20-second Silas scene.

## 4-Module Architecture (Use `scripts/engine.py` facade or import modules directly)
The engine is split into 4 isolated modules under `scripts/modules/` (specs in `modules/`) so each concern can be tuned without breaking the others:
1. **`world` (`scripts/modules/world.py`, `modules/world.md`)**: Background details (`sky`, `skyline`, `street`, `wall`, `window`), street/room props (`lamp`, `couch`, `desk`, `table`, `plant`, `streetlamp`), and in-world text/labels (`world_sign`, `tag`, `stamp`, `bubble`, `caption`, `parchi`, `rule_banner`, `card`, `counter`, `bigword`, `arrow_label`, `icon`).
2. **`look` (`scripts/modules/look.py`, `modules/look.md`)**: Character design (`CAST`, `POSES`, `_head_illustrated`, `head`, `character`), outline thickness & hatching (`hatch_clip`), eyebrows (`EXPR`), lighting & shadows (`glow`, `god_rays`, `fog`, `vignette`, `draw_ground_shadow`, `rim`), and color palette (`MOODS`, `SKINS`).
3. **`camera` (`scripts/modules/camera.py`, `modules/camera.md`)**: Smooth push-in on key words (`keyword_push_in`), character-to-character panning (`pan_between`), DoF blur (`blur_layer`, `fg_silhouette`), shot framing (`SHOT_PRESETS`, `cam_transform`), and shake limits (`MAX_SHAKE_AMP`, `shake_offset`, `flash`).
4. **`logic` (`scripts/modules/logic.py`, `modules/logic.md`)**: Wall/bounds clamping (`clamp_to_bounds`), character separation & overlap checks (`separate_characters`, `check_overlap`), and FK hand-to-prop attachment (`hand_world_pos`, `attach_prop_to_hand`).

## Bundled files (use these instead of writing from scratch)
- `scripts/engine.py`: Backward-compatible facade re-exporting `modules.core`, `modules.look`, `modules.world`, `modules.camera`, `modules.logic`.
- `scripts/indian_sets.py`: Reusable Indian cultural & dark mystery sets (`set_haveli`, `set_dark_corridor`, `set_village_night`) and props (`draw_arch`, `draw_marigold_garland`, `draw_diya`, `draw_rangoli`).
- `scripts/scene.py`: The original 20s Silas western scene, plus western buildings, mountains, and silhouette horse rider.
- `scripts/align.py`: `python3 align.py script.txt part1.mp3 [part2.mp3 ...]` builds `timing.json` from audio pauses when Whisper is unavailable.
- `scripts/audio_kit.py`: Real Horror/Cinematic SFX & BGM mixer (`AudioTimeline`, `PRESETS`, `find_audio`, `resolve_audio`) backed by 2,296 audio files in `assets/audio/` (`sfx-kit`, `halloween-soundboard`, `SoundMonster`, `Meta-open-sound`) with automatic voice-over sidechain ducking and `loudnorm=I=-14`.
- `scripts/sfx.py`: Procedural NumPy fallback SFX generator (`sfx.wav`) when synthesizing UI ticks/pops without audio files.
- `examples/money_explainer.py`: Full narrated explainer driven by `timing.json`. Run `TIMING=timing.json python3 money_explainer.py 1 qc|full`.
- `examples/dustwater_western.py`: 30s multi-character western with synthesized SFX. Run `python3 dustwater_western.py qc|full`.
- Requirements: `pycairo`, `numpy`, `pillow` (with `libraqm` for Hindi Devanagari shaping), and `ffmpeg`.

Pipeline for a narrated video: align voiceover -> design shot list with dynamic cuts -> QC 2x2 contact sheet -> full render -> `sfx.py` / ambient SFX -> mux (`loudnorm=I=-14`).

## Visual & Cinematography Rules (Mandatory for Cinematic/Horror/Mystery)
1. **Color & Mood:** Never use flat harsh primary colors (`#FF0000`, `#FFFFFF`) in dark/mystery scenes. Use desaturated moody palettes (`MOODS['horror']`, `'crimson'`, `'noir'`, `'mystic', `'haveli_dusk'`) with a balanced soft radial `vignette(c, 0.35–0.48)` (avoid crushing shadows below `Y < 20`).
2. **Character Design (Head, Eyes, Expressions):**
   - Use **`face_style='illustrated'`** (built into `girl`, `boy`, `meera`, `vikram`, `investigator`, `dadi`, `pandit`, `tantrik`) for the signature comic-ink horror look: tapered oval-heart jawline (female) or chiseled tapered jaw (male), slender neck with collarbone lines, parallel ink hatching shadows (`hatch_clip`), detailed brown iris with radial spokes + white catchlight, outer corner lashes (female), sculpted tapered eyebrows, shaped lips, and optional beauty mark (`mole=True`).
   - For elderly characters (`dadi`, `pandit`, or `elder=True`), the same illustrated face automatically adds silver-grey hair, forehead/smile/crow's-feet age lines, and heavier eyelids.
   - Match expression to every dialogue beat using `EXPR`: `neutral`, `happy`, `worried`, `angry`, `sly`, `think`, `sad`, `shock`, `fear`, `suspicion`, `intense`, `dread`, `smirk`.
   - Always keep idle breathing, subtle head sway, eye blinks (0.14s every ~3.5s), and a chin-to-neck cast shadow active.
3. **Lighting, Rim Light & Cast Shadows:**
   - Pass `rim=hexc('4cc9f0', 0.85)` (moonlight cyan), `rim=hexc('ff3838', 0.88)` (horror crimson), or `rim=hexc('ffb44c', 0.85)` (diya/lantern amber) + `ground_shadow=True` on `character()` to separate characters from dark backgrounds with 3D depth.
   - Layer `god_rays()` and `fog()` behind or over dark interiors and night exteriors.
4. **Depth of Field (Blur Effect):**
   - Wrap distant backgrounds in `blur_layer(c, bg_fn, radius=3.5–5.5)` when doing medium/close-up dialogue shots so the foreground character stays razor sharp.
   - Add blurred foreground framing via `fg_silhouette(c, kind='doorframe'|'pillar'|'branch'|'bars'|'table', blur_r=8.0)` on tension shots.
5. **Camera Movements, Close Framing & Dynamic Cuts (Every 3–5 Seconds):**
   - **Never place characters too far away** (avoid tiny figures that force mobile viewers to zoom in). Use base character `scale >= 1.50` in `wide` shots, keep `wide` establishing shots brief (2–3s), and spend **75%+ of the video** in **`medium`**, **`medium_close`**, **`closeup`**, and **`ecu`** cuts so faces, eyes, hatched shading, and expressions stay crisp and prominent on mobile screens.
   - Never hold a static shot for >5 seconds. Alternate between `SHOT_PRESETS`:
     - `'wide'` (`1.12 -> 1.22`): brief establishing shot (character still prominent)
     - `'medium'` (`1.45 -> 1.58`, `fy=0.44`): waist-up body language & dialogue
     - `'medium_close'` (`1.75 -> 1.90`, `fy=0.38`): chest-up dramatic interaction
     - `'closeup'` (`2.15 -> 2.35`, `fy=0.33`): shoulders & facial expression / eye reaction
     - `'ecu'` (`3.05 -> 3.35`, `fy=0.29`): extreme close-up on eyes or cursed prop (e.g. `laal_diary`, `diya`)
     - `'reveal'` (`1.75 -> 1.18`): fast zoom-out shock reveal
   - Use `shake_offset(t, amp=12, decay=4, t0=hit_t)` + `flash(c, t, hit_t)` on scares, thunder, or sudden realizations.
   - **Always apply all quality layers together** on every video: `face_style='illustrated'` + `EXPR` beats + `rim` light + `ground_shadow` + DoF `blur_layer` / `fg_silhouette` (cached per shot for fast mobile rendering) + `AudioTimeline` real Horror SFX/BGM with voice-over ducking.

6. **Background & Camera Angle Variety — Anti-Repetition Rules (MANDATORY):**
   - **Never repeat the same background composition for more than 2 consecutive shots.** Even within the same location (e.g., control room, haveli corridor), you MUST vary the camera angle and character framing across shots.
   - **Every location must be filmed from 3–4 distinct camera angles**, e.g.:
     - Front desk view (character faces camera, panel behind)
     - Side-angle / profile shot (character looks left, side-lit, control board visible at edge)
     - Over-shoulder shot (camera behind character, window or door in BG)
     - Under-desk / low-angle shot (tilted up at character from below)
     - POV shot (what character sees — empty corridor, flicker, shadow)
     - Insert / ECU prop shot (close-up on walkie-talkie, matchstick, diary, door handle)
   - **No character should stay in the same screen position (same `cx`, same `scale`, same angle) for more than one consecutive cut.** Each cut = new position or angle.
   - Use different `cam_transform()` `focus=(x, y)` and `zoom` values per angle to achieve visual variety within the same drawn set.

7. **Script-Action Illustration Rule (MANDATORY — No Skipping Physical Actions):**
   - **Every specific physical action mentioned in the voiceover script MUST have a dedicated illustrated visual shot.** Expression changes (`EXPR`) alone are NOT sufficient to replace physical actions.
   - Required dedicated draw functions / shots for common horror actions:

     | Script action | Required visual |
     |---|---|
     | Character holds/listens to phone / walkie-talkie | `ecu` or `closeup` with prop at ear |
     | Character writes / pen drops on register | Insert shot of hand + pen + register page |
     | Character runs (outside, corridor, tracks) | Side-view running pose with motion blur / speed lines |
     | Character crouches / hides under desk | Low-angle shot, character crouched, desk visible overhead |
     | Matchstick lighting (1st, 2nd, 3rd attempt) | `ecu` flame insert — each attempt a separate cut |
     | Cold breath / frost / mist visible | Extreme close-up on face + visible breath puff / window frost |
     | Blurry light / yellow glow outside window | Character silhouette + window insert cut showing glow |
     | Ritual circle / bhasm / rangoli drawn on floor | Top-down or angled `ecu` of floor with drawn pattern |
     | Lantern / torch beam hits ghost face | Insert shot of beam + ghost face illuminated |
     | Character looks out window (blurry outside) | Over-shoulder POV through window with DoF blur outside |
     | Clock / time reference in script | Insert ECU of clock face / register entry |

   - Create a **dedicated draw function** for each major physical action scene. Never skip a scripted physical action by substituting a "talking head" shot.
   - **Prop insert shots:** Any prop mentioned >2 times in a script (phone, diary, matchbox, lantern, keys) must have at least one dedicated ECU insert cut.

8. **Scene Transition & Beat Diversity (Per Episode):**
   - Minimum scene variety per 5-minute episode:
     - ≥ 8 distinct background compositions (not just expression swaps)
     - ≥ 4 POV / insert shots (what character sees, prop close-ups)
     - ≥ 2 running / movement shots (character physically moving, not static)
     - ≥ 1 ritual / supernatural visual shot (bhasm circle, ghost face, light anomaly)
   - Avoid "talking head" sequences longer than 15 seconds. After every 2 dialogue shots, insert 1 action/environment/insert shot.
   - BGM transitions: shift `AudioTimeline` mood at each scene change — never loop same BGM cue for >60 seconds without variation.

## Rules & Defaults
- **Original characters only.** Never draw copyrighted game/film/TV characters. Use archetypes (`vikram`, `meera`, `investigator`, `pandit`, `tantrik`, `dadi`, or original names).
- Default output: `1920x1080`, `30fps`, H.264 CRF 18 `-preset veryfast`, `yuv420p`. For `9:16` Shorts/Reels, set `W=1080, H=1920` and frame character at ~60% height.
- **Hindi / Devanagari Text:** Never pass Devanagari strings straight to Cairo's toy `show_text()` (matras break). `engine.py` automatically routes Devanagari text through `hindi_text()` (Pillow + `libraqm` + `/system/fonts/NotoSansDevanagari-VF.ttf`) inside `tag()`, `bubble()`, `caption()`, `parchi()`, `rule_banner()`, and `bigword()`.
- **QC First:** Always render a 2x2 contact sheet (`qc` mode) or sample still and view it before running a full MP4 encode. Verify zero overlaps between overlays, garlands, and character heads.

## Hindi Channel Storytelling Playbook (Unique Identity Strategy)
When building Hindi Horror/Folklore, True Crime, Dark Psychology, or Mythology episodes:
1. **Connected Universe & Recurring Anchor:** Anchor episodes around 1–2 recurring characters (e.g., `investigator` / `vikram` with a signature prop like a **Laal Diary** (`diary` icon / `laal_diary=True`)) so viewers attach to the channel rather than one-off stories.
2. **Niyam / Rules Mystery Formula (Upgraded):**
   - Use second-person POV (`"Aap"`, `"Tum"`) + relatable Indian settings (Haveli, Sarkari Hospital night duty, Village Peepal/Courtyard, Night Train, Terahvi/Shaadi rituals).
   - Go beyond jump scares: add **Layer 2 (Investigation / Decoding)** using `parchi()` notes and `rule_banner()` + **Layer 3 (Psychological/Emotional Plot Twist)** at the climax.
   - For multi-part series (`8–12 min` or 2–3 parts), end on an interactive cliffhanger prompt.

## Core API Quick Reference (`engine.py`)
```python
# Character with cinematic rim light, ground shadow & expression:
character(c, 'vikram', t, pose='hold', expr='suspicion',
          rim=hexc('4cc9f0', 0.85), rim_side=1, ground_shadow=True)

# Depth-of-field blurred background + sharp character + blurred foreground frame:
blur_layer(c, lambda ctx: set_dark_corridor(ctx, t, mood='horror'), radius=4.5)
character(c, 'meera', t, pose='idle', expr='fear', rim=hexc('ff3b3b', 0.9))
fg_silhouette(c, kind='doorframe', blur_r=8.0)

# Dynamic camera + handheld shake:
shk = shake_offset(t, amp=14, decay=3.5, t0=2.0)
c.save(); cam_transform(c, lt, dur, depth=1.0, zoom=(1.36, 1.48), focus=(960, H*0.44), shake=shk)
# ... draw world/character ...
c.restore()

# Rules Horror / Mystery overlays (supports Hindi Devanagari & Hinglish):
rule_banner(c, t, 0.5, 4.5, "NIYAM #1", "आठवें फेरे पर हाथ छोड़ देना")
parchi(c, t, 1.0, 1450, 480, "पुरानी पर्ची", ["1. आधी रात को बाहर मत देखना", "2. दिया बुझने मत देना"])

# Real Horror BGM + Synced SFX + Voice-Over Ducking:
from audio_kit import AudioTimeline
ax = AudioTimeline(dur=30.0)
ax.add_bgm("bgm_horror", vol=0.22)
ax.add_sfx("door_creak", t=1.2, vol=0.75)
ax.add_sfx("riser_2s", t=6.0, vol=0.70)
ax.add_sfx("jumpscare", t=8.0, vol=0.85)
ax.render("final_audio.m4a", voice_path="voiceover.mp3", duck_bgm=True)
```

## Upgrade Framework & Quality Tools (Mandatory for All Versions)
See [UPGRADE_FRAMEWORK.md](UPGRADE_FRAMEWORK.md) for the complete 5-Step Upgrade Loop:
- `scripts/checkers.py`: Pre-render **Logic Checker** + **Framing Checker** (`run_preflight_checks(shots, strict=True)`). Never render a final MP4 unless both checkers pass with **0 errors**.
- `scripts/measure_compare.py`: Numbers-only `Measure -> Compare -> Fix` tool comparing 20 reference frames vs 20 rendered frames (brightness, shadow %, saturation, contrast, outline thickness variation).
- `scripts/save_version.py`: Immutable version snapshotter saving to `/storage/emulated/0/SKILLSSS /versions/<tag>/` before/after changes (Root Cause First rule: diagnose exact code root cause before re-editing persistent bugs).

## Workflow
1. **Intake:** Lock niche (Horror/Folklore, True Crime, Dark Psychology, Mythology, or Explainer), recurring character(s), mood palette, length, aspect ratio (`16:9` or `9:16`), and script/voiceover.
2. **Shot list (3–5s cuts):** Alternate `wide -> medium -> closeup -> ecu -> reveal` with matching `EXPR`, `rim` light color, DoF blur, and overlay timings (prefer `pan_between()` over jump cuts where natural).
3. **Build** scene script importing `engine` (or `modules.world`, `modules.look`, `modules.camera`, `modules.logic`) + `indian_sets`.
4. **Pre-Render Gate (`0 errors` required):** Run `scripts/checkers.py` (`run_preflight_checks`) to verify zero character/wall collisions, zero floating props, zero cropped heads, and zero caption-over-face overlaps.
5. **QC & Measure:** Render stills / 2x2 contact sheet, inspect visually, and run `scripts/measure_compare.py` against reference frames.
6. **Render & Mix:** Pipe `surf.get_data()` to `ffmpeg`, synthesize/mix SFX (`audio_kit.py` / `sfx.py`) + ambient bed + voiceover (`loudnorm=I=-14`), and save skill snapshot via `scripts/save_version.py`.
