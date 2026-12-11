# Free Hindi TTS voices: licence check for a monetized channel

Checked 2026-12-11 by reading each model's own card and licence metadata on Hugging Face
(huggingface.co API and the model files). Nothing was downloaded except these text files.
"Verified" means the licence text or licence field was read; "not verified" means the page
holding the terms could not be reached from the cloud session and is listed as an open item.

## Verdict

| Voice / model | Licence of the model | Training data | Commercial use | Size | Status |
|---|---|---|---|---|---|
| **Kokoro-82M** (hexgrad), Hindi voices `hf_alpha`, `hf_beta`, `hm_omega`, `hm_psi` | Apache 2.0 (model card, licence field, and GitHub repo) | Card: "trained exclusively on permissive/non-copyrighted audio data" plus listed CC BY sets | **Yes** (Apache 2.0) | ONNX: 325 MB full, 92 MB quantized; each voice 0.5 MB | **Recommended to evaluate.** Hindi voices are graded **C** by the author (small amount of data); quality must be judged by ear. Uses eSpeak NG (GPL program) only to turn text into phonemes; the audio is not GPL. |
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
