# Play Along

A one-page piano practice tool. It listens to a real (acoustic) piano through the phone's mic,
lights the next keys, and waits until you play them. Songs come from MIDI files you open on the phone;
nothing is uploaded anywhere — audio is analysed in the browser.

- `index.html` — the whole app
- `test/listen_test.py` — headless check: feeds fake piano strikes into the listener (right notes, wrong neighbours, octaves, chords) and loads `test/sample.mid`
