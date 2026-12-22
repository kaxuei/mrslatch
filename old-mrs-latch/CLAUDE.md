# Old Mrs Latch: standing rules

These hold for every video. The current job is in `HANDOFF.md`, and the commands are in `README.md`.

## The one rule

The object on the table is the lie. Its shadow is the truth. People are only ever shadows.

## Look (approved, don't change)

- Real-looking objects on a painted table, a matte plaster wall, one warm lamp low behind the viewer.
- Every shadow starts at the foot of its object. It is sharp there and softer farther away.
- True secrets are red: wall #D3432D, shadow #591111, table #963326. Monsters are night blue: #6D87B6, #283152, #4C5E7F. Sunrise is #C37563. Never black.
- Words are cut out of a shadow in cream (#E8D6AE), in TeX Gyre Adventor Bold, two or three lines, open and shut like a shutter. Every spoken line is on screen.
- True secrets: a keyhole and one brass key for each person who knows. The number of keys is the true count. Someone who never knew gets neither. Monsters: no keys, and the last line is the broken rule.
- Monsters may have one eye of light. Humans have no eyes.
- The viewer's own shadow slides in at the end.

## The finish to keep (approved December 23, 2026)

Scene 1 of episode 6 set this standard. Use it for every new episode, and for the repairs of episodes 2 to 5. `ep6.py` is the example to copy. `reference/4_good_episode6.jpg` shows it.

- **Surfaces:** plaster with trowel marks, worn planks. The lamp makes a warm pool and catches the bumps. (`surf6.py`)
- **Objects:** wear, lettering and small things around them that belong to the story. Each one darkens the table where it touches.
- **Shadow in layers:** what stands behind is sharp, what stands in front is soft, and the layers slide past each other when the lamp swings. (`Sh(z)` in `sh6.py`, `DEEP` in `ep6.py`)
- **Light gets through thin things:** wings, petals, leaves and cloth let some through, with their veins and folds darker. Painted wings stain the light a little.
- **Tone inside the shadow:** big shapes are deepest in the middle, thin parts are lighter, trowel marks still show, and red light comes back up from the table. (`extras` in `sh6.py`)
- **One outline:** draw the object and its shadow from the same numbers, so the shadow always matches. Look at hands, feet, knees and faces at three times the size before you film.
- **Movement:** the lamp has weight. It leans back, swings, goes a little too far and settles. Loose things shiver and stop. The camera really travels, so near things slide past far ones. (`eng6.py`)
- Show previews of the real 3D scene, never flat sketches.

## Movement

- 1080 x 1920, 24 frames a second, about 66 seconds. Shadows hold still, then move fast, on every second frame.
- By about three seconds the lamp swings and the shadow changes.
- The camera moves in 2 to 3% during a scene.
- Something meaningful changes every two to three seconds, with a quiet moment before the last line.

## Never

- Fades, glow, floating dust, black backgrounds, captions laid on top, one word in another color.
- Arms or hands that hold or do nothing. They look pinned on.
- Round 3D characters, outlines, cartoon faces.
- Filipino stories, "Part 2" endings, asking for likes or shares.
- Stories about suicide, self-harm, sexual content or gore. Keep it fine for teenagers.
- Invented facts in a true story. Two sources you opened, or drop it. In folklore, say which parts we made up.

## Her voice

- Gemini 3.8 Flash TTS, voice Gacrux, through the treg connector: `google-ai.voice-gen.gemini-3-8-flash-tts`.
- One `parts` entry per line, each with its own `speechMetadata.style`. Put this direction in every style, then a few words for the feeling of that line:

  > A woman of about seventy telling one person a secret across a small wooden table, late at night. Dry, kind, unhurried, very close to the microphone. She says each sentence in one breath, without breaking it up. Flat and matter-of-fact, never theatrical, with a hint of a smile on the last line. Neutral international English.

- Record about 20 seconds at a time. Start each piece with "These three men never existed." and cut that line off later.
- Compare with `voice/ferry2.wav`. Inside `voice/`, `python3 tk.py ferry2` shows a recording's timing and pitch. Middle pitch belongs between 115 and 150 Hz.
- She states facts in short plain sentences. No "imagine", no "did you know". She says the twist once and stops.
- No music. Loudness is about -16 LUFS. Her voice stays at least 15 dB above the other sounds.

## Money and accounts

- Each voice call costs about 0.6 to 0.9 US cents, from a shared balance. Tell me the total and get a yes before the first paid call. Never go over 10 cents for one video without asking again.
- If treg isn't connected, ask me to connect it. Never ask for a key or password in chat, and never save one in a file.
- I do every sign-up, login and post. The AI label goes on in every app.

## Files

- Give each new video its own story file, such as `ep6.py`, and leave the old ones alone. Ask before you delete anything.
- `sets.py` and `ep1.py` are the best examples of staging. Don't copy the staging in `ep2.py` to `ep5.py`. Their sound and word timing are fine to reuse.
