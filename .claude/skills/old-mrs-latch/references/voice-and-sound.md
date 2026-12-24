# Her voice and the sounds

## Her voice

She is recorded through the treg connector. If it isn't connected, ask the person to connect it. Read the Treg skill, check the balance, say the total, and wait for a yes before the first paid call.

One call holds one piece of about 20 seconds. Longer pieces drift to a higher voice. This is the form that worked:

```json
{"endpoint_id": "google-ai.voice-gen.gemini-3-8-flash-tts",
 "query": {"model": "gemini-3.8-flash-tts"},
 "max_cost_usd": 0.05,
 "idempotency_key": "oml-ep10-a1",
 "body": {
  "contents": [{"parts": [
    {"text": "These three men never existed.", "speechMetadata": {"style": "<direction> Low and quiet."}},
    {"text": "Nobody has ever answered this door.", "speechMetadata": {"style": "<direction> Low and level."}}]}],
  "generationConfig": {"responseModalities": ["AUDIO"],
    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Gacrux"}}}}}}
```

- `<direction>` is the paragraph in `CLAUDE.md` under "Her voice", word for word, in **every** line's style. Add only a few words for the feeling of that line. Leave the hint of a smile for the last line.
- Every piece starts with "These three men never existed." It sets her pitch. It is cut off later, so never use its seconds.
- Use a fresh `idempotency_key` for a new take, and the same one to retry a call that dropped.
- Save the tool's answer as JSON. Inside `voice/`, `python3 tk.py v10a answer.json` writes `v10a.wav` and shows its cost, timing and pitch.

**Check every piece:** `python3 S/words.py v10a` prints each word with its second, and the middle pitch. It must be 115 to 150 Hz, close to `voice/ferry2.wav`. Outside that, record the piece again under a new name (`v10b2`) and keep count of the cost. The seconds from `words.py` can be .15 off. Take the exact start and end of each line from `tk.py`, which measures the sound itself, and use `words.py` to know which words lie between. Compare every word with the script. You can't hear it, so tell the person that.

## Timing

In the story file, `LN` holds one entry per line: text, recording, first second, last second, and the silence before it. Everything else takes its time from there: `V[i]` is when line i starts, `E[i]` when it ends. Never type a bare number of seconds for something that belongs to a line, or it will slip when a pause changes.

- First line at .30, so the latch is heard before her.
- .35 to .60 between lines inside a thought, .60 to 1.0 where the picture has something to show. Never over 1.3.
- The longest pause comes before the last line, up to 2 seconds, with nothing behind it.
- She keeps her slow voice. What gets shorter is the empty time: episodes 2 to 8 were silent for about a third of their length.

## Sounds

`epNmix.py` lists every sound. `hit(12.4,'knock1',.7)` puts the **loudest moment** of a sound on second 12.4, so a door that creaks for a second and then falls shut lands on the frame where it shuts.

**Where a sound comes from, in this order:**

1. **The box:** about 90 sounds that come with the skill. `python3 S/sfx.py list door`. They need no installation, no internet and no credit.
2. **earshot,** for what the box lacks: `python3 S/setup.py sounds` once, then `python3 S/sfx.py make cork "a cork pulled out of a bottle"`. It knows 922 sounds, and the everyday ones are learned from recordings. It always gives you a file, even for a thing it does not know ("a wooden chair falling over" came back as an invented whoosh). `sfx.py` prints CAREFUL then: take another one.
3. **A real recording** from Openverse: `python3 S/openverse.py "enamel bowl"`, then `openverse.py get 3 bowl_down`. Only public domain, unless you ask for more, and then the credit line goes into the pinned comment.
4. **Home-made** from `sound.py`, `sfx2.py`, `ep7mix.py`, only for what nobody can record, such as a goblin's stomach: `home(12.4,fx.grumble(.8),.5,'grumble')`.

The person compared five sounds on December 24, 2026 and chose the new ones over the home-made ones. Old episodes keep theirs unless they ask.

**The signature:** `hit(.12,'latch',.62)` opens every video. The same file, loudness and second each time. Never change it, and use it nowhere else.

**What gets a sound:**

- Each lamp swing, and each thing that touches, falls, opens or breaks. A thing that only appears usually gets none.
- The sound of what the object is made of: paper is paper, enamel is a pan. Not the sound of a feeling.
- 4 to 9 sounds in ten seconds. More, and none is noticed. Never two at once that matter.
- The biggest sound belongs to the turn. Take away everything around it for half a second first.
- Things that repeat take turns: `takes([3.1,3.6,4.1],['step_wood1','step_wood2','step_wood3'],.5)`.
- One quiet place for each scene with `bed_of('wind',seconds,.005)`. .003 is hardly there, .008 is weather. Complete silence sounds like a mistake, except behind the last line, where it is the point.
- Never lay a new sound over an old one for the same thing. Replace it.
- No music.

**Checks:** `sound()` turns an effect down by itself when it covers her, then the place. The printed "lowest" must be at least 15. `python3 S/ears.py ep10` measures whether each sound is on its frame, looks for holes and for sounds used too often, and names three seconds for the person to listen to. With `python3 S/setup.py ears` (about 2 GB, once per computer) it also runs earshot's listening models over the finished film. They judge, they don't enjoy: say "measured", never "it sounds good".

`fin.py` sets the final loudness to about -16 LUFS. The effects alone are kept in `out/<tag>_sfx.wav`, in case the person wants to mix them again.
