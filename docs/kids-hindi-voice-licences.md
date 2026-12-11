# Free Hindi TTS voices: licence check for a monetized channel

Checked 2026-12-11 by reading each model's own card and licence metadata on Hugging Face
(huggingface.co API and the model files). Nothing was downloaded except these text files.
"Verified" means the licence text or licence field was read; "not verified" means the page
holding the terms could not be reached from the cloud session and is listed as an open item.

## Verdict

| Voice / model | Licence of the model | Training data | Commercial use | Size | Status |
|---|---|---|---|---|---|
| **Kokoro-82M** (hexgrad), Hindi voices `hf_alpha`, `hf_beta`, `hm_omega`, `hm_psi` | Apache 2.0 (model card, licence field, and GitHub repo) | Card: "trained exclusively on permissive/non-copyrighted audio data" plus listed CC BY sets | **Yes** (Apache 2.0) | ONNX: 325 MB full, 92 MB quantized; each voice 0.5 MB | **Integrated: the studio's default voice** (listening test approved 2026-12-11). Hindi voices are graded **C** by the author (small amount of data); quality must be judged by ear. Uses eSpeak NG (GPL program) only to turn text into phonemes; the audio is not GPL. |
| SYSPIN Hindi Female / Male VITS (`SYSPIN/tts_vits_coquiai_Hindi*`) | CC BY 4.0 (Hugging Face licence field) | SYSPIN corpus, IISc / SPIRE Lab | Probably yes, **with attribution** | 333 MB each, TorchScript (needs PyTorch) | **Not verified**: the corpus licence page (spiredatasets.ee.iisc.ac.in) was not reachable from this session. The model card has no text beyond the licence tag. |
| Piper `hi_IN-priyamvada-medium`, `hi_IN-pratham-medium` (in use today) | Voice card: dataset licence CC BY-NC-SA 4.0 | AI4Bharat indic corpus | **No** (non-commercial) | 64 MB each | Blocked when `KIDS_COMMERCIAL_USE=1`. |
| Piper `hi_IN-rohan-medium` | Voice card points to the IIT Madras "License For Use of Indic TTS" | IndicTTS Hindi Mono Male | Unknown | 63 MB | **Not verified**: www.iitm.ac.in was not reachable. Treated as not commercial. |
| AI4Bharat IndicF5 | MIT (model) | Rasa (CC BY 4.0), **IndicTTS** (IIT Madras licence), LIMMITS, IndicVoices-R (CC BY 4.0) | Unknown until the IndicTTS and LIMMITS terms are read | 1.4 GB, gated | Not recommended yet; needs a reference voice clip, which needs its own rights. |
| SPRINGLab F5-Hindi-24KHz | CC BY 4.0 (model) | IndicTTS Hindi (IIT Madras licence) + IndicVoices-R | Unknown (same IndicTTS question) | 3.2 GB | Not recommended yet. |
| AI4Bharat Indic Parler-TTS | Apache 2.0 (model) | 1,806 h multilingual set | Model yes; data terms not fully listed | 3.8 GB, gated | Too large and slow for CPU daily runs. |
| Meta MMS-TTS Hindi (`facebook/mms-tts-hin`) | CC BY-NC 4.0 | | **No** | | Excluded. |
| eSpeak NG Hindi | GPL-3.0 program; generated audio is free to use | rules, not recordings | **Yes** | installed | Commercially safe but robotic. Opt-in only: `KIDS_HINDI_ENGINE=espeak`. |

## Recommendation

1. Evaluate **Kokoro-82M Hindi** first: Apache 2.0 weights, permissive training data, small and
   fast on CPU. This needs your approval to download the quantized model (about 92 MB) plus the
   `kokoro-onnx` Python package, then a listening test of all four Hindi voices on pilot lines.
   If they sound acceptable, it gets an engine in `hindi_voice.py` and a `VOICE_LICENSES` entry
   with `commercial: True`.
2. If Kokoro's Hindi is not good enough: read the SYSPIN corpus licence (needs network access
   to spiredatasets.ee.iisc.ac.in or a copy of the licence from you). If it is CC BY 4.0, the
   SYSPIN VITS voices are the next candidate (333 MB each, with PyTorch).
3. Until one of these is approved and installed, keep the channel non-monetized, or run with
   `KIDS_COMMERCIAL_USE=1` and `KIDS_HINDI_ENGINE=espeak`.

## Kokoro test results (2026-12-11, cloud session, approved download)

Downloaded from huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX into `data/voices/kokoro/`
(gitignored), each file checked against the SHA-256 Hugging Face publishes:

| File | Bytes | SHA-256 |
|---|---|---|
| onnx/model_quantized.onnx | 92,361,116 | fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478 |
| voices/hf_alpha.bin | 522,240 | 040be6a4425411cc01fda5fd06693c76bfa78572632852bc8cda9c99232ffb56 |
| voices/hf_beta.bin | 522,240 | cd83ae0bb9b2e4e4fb92b4973bd8d1822ca0036d3c498bf4fc89aa8e33917cc7 |
| voices/hm_omega.bin | 522,240 | b02d9222d9ed00ce26b302173a862c2c93f96cc40b5c422b8d14910b9ff34137 |
| voices/hm_psi.bin | 522,240 | 644daf88ba8aeb7bd08950bbdcd4453bb280864e49dc4df93fabc6be32e03f37 |

Runtime: `pip install kokoro-onnx` (0.6.1; pulls phonemizer 3.6 and espeakng-loader, both
GPL programs used only to turn text into phonemes; onnxruntime was already installed).

Measured (no listening possible in the cloud session):

- All 79 pilot lines spoke without error: 307.5 s of speech (Piper: 324.6 s), 8.3-13.2 Hindi
  characters a second, no silent, clipped or truncated clip. Synthesis took 84 s on 4 CPUs.
- Pitch: female voices 185-220 Hz, male 132-142 Hz, so the existing character pitch plan works
  (narrator hf_beta, Lulu hf_alpha, Bunny and the tree hm_psi, Pip and Momo hm_omega).
- The Hindi full stop "।" is dropped by the phonemizer; replacing it with "." gives proper
  sentence pauses (the tree's three-sentence line gets three pauses; Piper gives one).
- hf_alpha can peak slightly above full scale: an integration needs a -1 dBFS limiter.
  Kokoro is about 3 dB quieter than Piper: level matching is needed in the mix.
- Phonemes come from the same eSpeak NG Hindi rules Piper uses, so the same small schwa
  mistakes appear in both (for example रहता is read with an extra vowel).
- The author grades these Hindi voices C. Whether they sound natural and clear to a child is
  the open question: `kokoro-listening-test.mp4` (A = Piper, B = Kokoro, 10 pilot lines) is the
  test for a human listener.

## Integration (2026-12-11, after the listening test was approved)

- `hindi_voice.py` has a `kokoro` engine and prefers it to Piper and eSpeak NG. Files are used
  only if all five match their published size and SHA-256.
- `VOICE_LICENSES` records `kokoro-82m-v1.0` and the four voices as Apache 2.0, commercial use
  allowed, so `KIDS_COMMERCIAL_USE=1` accepts Kokoro and validation passes the licence check.
- Lines are levelled to −15 dBFS RMS with a −1 dBFS peak ceiling; "।" becomes a sentence pause.
- The Windows worker downloads the files only with `KIDS_KOKORO_DOWNLOAD=1`.
- Cloud check on the pilot: 79 lines, 390.5 s timeline, subtitles 79/79 in sync, licence check
  passes in commercial mode. Not run: Kokoro on Windows, and a full render with this voice.

This is a technical licence reading, not legal advice. For a monetized channel, keep a copy of
each licence with the episode files.

## Sources read

- https://huggingface.co/hexgrad/Kokoro-82M (README.md, VOICES.md, licence field: apache-2.0)
- https://github.com/hexgrad/kokoro (Apache-2.0)
- https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX (file sizes, apache-2.0)
- https://huggingface.co/rhasspy/piper-voices (voices.json; MODEL_CARD of priyamvada, pratham, rohan)
- https://huggingface.co/SYSPIN/tts_vits_coquiai_HindiFemale and ...HindiMale (licence field cc-by-4.0)
- https://huggingface.co/ai4bharat/IndicF5, https://huggingface.co/ai4bharat/indic-parler-tts
- https://huggingface.co/SPRINGLab/F5-Hindi-24KHz, https://huggingface.co/datasets/SPRINGLab/IndicTTS-Hindi
- https://huggingface.co/facebook/mms-tts-hin (cc-by-nc-4.0)
- Not reachable from the session: https://www.iitm.ac.in/donlab/indictts/downloads/license.pdf,
  https://spiredatasets.ee.iisc.ac.in/syspincorpus
