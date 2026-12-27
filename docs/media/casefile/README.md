# CaseFile · Show what broke

[Watch the film](CaseFile.mp4) · [Transcript](transcript.txt) · [Captions](captions.srt) · [Try CaseFile](../../../README.md)

## Reproduce the invoice example

Run `node measure.mjs` from this directory with Kujo and POSIX diff available. The script creates two sample text files in a private temporary directory outside Git. One has total=42 and the other total=41. It invokes CaseFile 1.0.3 using the absolute path to the repository entry point.

```sh
kujo run /path/to/casefile.kujo -- capture --name invoice --mirror-exit-code -- diff expected.txt actual.txt
```

Here diff reports a mismatch. The mirror flag returns its exit code of 1 after a successful capture. The [selected evidence](proof.json) lists the twelve files from this run. The film highlights combined.log, the command and status from case.json, and the checklist in handoff.md. The document tabs present selected fields and paraphrased instructions. They illustrate how to read a bundle. The full capture stays local and the measurement script removes its temporary directory after use. Review plaintext artifacts before sharing any real bundle.

## Production

The camera rises over twelve leaves that settle between two covers, one leaf for each captured file. This original Bloodshot scene uses the camera approach from Celadon. Set BLOODSHOT to a configured checkout at a08a238 and run `bash bloodshot.sh` to rebuild archive.mp4. The [CaseFile dither print](https://kujolang.ai/assets/images/ecosystem/casefile-evidence-bundle.webp), K and Departure Mono come from kujolang.ai.

Use Node 26 and FFmpeg. Run `npm ci` and `bash render.sh preview` for stills. Sound supplied the instrumental score. ElevenLabs v4 Siren narrates the eight cues in script.json. With authorized credits, copy script.json to voice.json and run `node narrate.mjs --allow-tts` to generate missing takes. Keep credentials and raw takes local. With cached takes, run `bash render.sh` to duck the score under narration and render the film. Run `node check.mjs` to replay the demo and check the exported video and embedded captions.
