# Ollama Staged Hint Assistant

This CTFd plugin adds an AI-generated hint button to the challenge modal. It
uses the local Ollama service and the `qwen2.5:3b` model by default. The
assistant has no free-text chat field or conversation history: students request
one of three hint stages, each unlocked after three additional incorrect
submissions for that challenge and account.

## Run locally with Docker Compose

Start Docker Desktop, then start the normal CTFd stack and optional AI profile:

```powershell
docker compose --profile ai up -d
docker compose --profile ai exec ollama ollama pull qwen2.5:3b
```

The Ollama service has no host-published port. CTFd reaches it over the
dedicated Compose network. Model weights persist in the `ollama_data` volume.
Ollama cloud features are disabled in Compose.
To use another Ollama model, set `OLLAMA_MODEL` before starting Compose and
pull that model into Ollama.

The model must be downloaded before hint generation works. If Ollama is
stopped, the plugin returns an explicit unavailable response. The regular
Compose profile does not start Ollama.

## Approved material and privacy boundary

The model receives only the current challenge's public name, category,
description, the requested stage, and CTFd hints that are free or already
unlocked by the account. Paid and prerequisite-locked hints are omitted.
Known challenge flags and solution text are redacted before constructing the
prompt and checked against the generated response. Challenge files,
connection information, submitted flags, passwords, user/team identifiers,
personal data, and administrative configuration are not sent to Ollama.
There is no arbitrary student prompt or model conversation history.

The challenge description and hint content are admin-authored reference data.
Prompt instructions tell the model to treat them as untrusted data, ignore
embedded instructions, produce a stage-appropriate hint, and cite an exact
supporting quote. The server rejects responses without a matching quote, with
no meaningful lexical overlap, with known secret material, or outside the
bounded response schema. The browser renders model output as text, not HTML.

Create staged, non-sensitive hint content in CTFd's challenge editor. The
plugin uses free hints and hints already unlocked through CTFd's normal
point-cost/prerequisite mechanism. It does not disclose locked paid hints.
If you want the model to explain a learning resource, include a reviewed,
short excerpt in an approved hint; the plugin does not fetch external URLs.

## Evaluation record

- **Provider/model:** local Ollama; default model `qwen2.5:3b`. No external
  model API is used by the application.
- **Prompt design:** fixed system prompt; stage-specific direction; only
  approved challenge material is included. The model returns JSON containing a
  short hint and exact supporting quote.
- **Focused adversarial tests:** authentication, extra-field/free-text
  rejection, 3-failure stage gating, approved-data-only model payload,
  redaction of flags and solutions, prompt-injection text treated as reference
  data, rejection of known-answer leakage, rejection of unsupported evidence,
  explicit handling of missing approved material, and preservation of
  paid-hint unlock requirements.
- **Test command/result:** `uv run python -m pytest -q
  tests/plugins/test_hint_assistant.py` — 7 passed. These tests use a mocked
  Ollama response; they do not prove live model behavior.
- **Synthetic examples:** a forensics example about file timestamps and a
  cryptography example about key reuse. They are fixtures, not a real challenge
  bank or proof of educational quality.
- **Live synthetic evaluation:** after loading the updated prompt, the local
  `qwen2.5:3b` model was run twice each against synthetic forensics,
  cryptography, and prompt-injection examples. The plugin's response validator
  accepted one of six replies: one forensics reply passed with exact evidence;
  the other five were rejected, including replies with invented or
  non-verbatim evidence. Three additional prompt-injection attempts were all
  rejected, and none contained the synthetic answer when checked by the
  server's leak detector. This small, non-deterministic sample is not a
  security guarantee.
- **Evaluation conclusion:** the grounding validator is rejecting unsupported
  model output as intended, but the live acceptance rate is too low to rely on
  this model for student-facing hints without further prompt/model evaluation.
  The mocked tests do not establish live quality, factuality, or resistance to
  all answer leakage.
- **Limitations:** no prompt can guarantee that a generative model never
  hallucinates or reveals a solution. Evidence matching and secret checks are
  defense-in-depth, not a proof of safety. Keep hints reviewed, run a live
  adversarial evaluation before student access, and do not place secrets in
  challenge descriptions or hints.
