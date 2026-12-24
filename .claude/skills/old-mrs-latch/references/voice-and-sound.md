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

Leave .5 to 1.1 seconds between lines, and more where the picture has something to show. Leave the longest pause before the last line.

## Sounds

`epNmix.py` lists each sound as (second, sound, loudness). All of them are made from scratch in `sound.py`, `sfx2.py`, `ep7mix.py` and `ep8mix.py`. Read their one-line descriptions before you write a new one.

- Give one sound to each lamp swing and each thing that moves. Tie them to the same names (`SW[2]`, `COME`) as the picture.
- Give each scene one quiet sound of its place. Have nothing behind the last line.
- `sound()` turns a sound down by itself when it covers her. The printed "lowest" must be at least 15.
- There is no music.
- `fin.py` sets the final loudness to about -16 LUFS.
