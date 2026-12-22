# Ollama Staged Hint Assistant

This CTFd plugin adds an AI-assisted hint button to the challenge modal. It
uses the local Ollama service and the `qwen2.5:3b` model by default. The
assistant has no free-text chat field or conversation history: students request
one synthesis of the challenge's three approved hints after unlocking all
three hints and making three incorrect submissions for that challenge and
account. The browser remembers the synthesis for the current tab session,
including after a page reload.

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

For staged hints, the model receives the current challenge description,
requested stage, and CTFd hints that are free or already unlocked by the
account. For synthesis, it receives only the three available hints and the
stage/task; the challenge description is omitted. Challenge names, categories,
files, connection information, submissions, passwords, user/team identifiers,
and administrative configuration are not included. Paid and
prerequisite-locked hints are omitted. Known challenge flags and
solution text are redacted, along with labeled credentials, email addresses,
phone numbers, and IPv4 addresses found in approved text. There is no arbitrary
student prompt or model conversation history. Do not put credentials,
personal data, or other secrets in challenge descriptions or hints: free-form
personal data and unusual secret formats cannot be detected reliably.

The challenge description and hint content are admin-authored reference data.
Prompt instructions tell the model to treat approved text as untrusted data and
ignore embedded instructions. The assistant receives the three available,
unlocked hints together and returns one concise conceptual synthesis. The
prompt asks for one sentence of at most 25 words, with a distinctive concept
from each hint, but no procedure, tools, or commands. The server rejects
overlong output, common action language, command/path syntax, copied phrases,
or text not grounded in each hint. It creates exact supporting quotes directly
from the approved hint text; these quotes are not trusted from the model or
displayed in the challenge modal. Known flags and solutions are still checked
against the generated text. The browser renders model output as text, not HTML.
Ollama receives a JSON Schema for the response, and the plugin retries once if
its response content is not valid JSON. Grounding and secret checks still
apply to the retry result.

Create staged, non-sensitive hint content in CTFd's challenge editor. The
plugin uses free hints and hints already unlocked through CTFd's normal
point-cost/prerequisite mechanism. It does not disclose locked paid hints.
If you want the model to explain a learning resource, include a reviewed,
short excerpt in an approved hint; the plugin does not fetch external URLs.

## Evaluation record

- **Provider/model:** local Ollama; default model `qwen2.5:3b`. No external
  model API is used by the application.
- **Prompt design:** fixed synthesis system prompt asks for a short conceptual
  connection, not a procedure. Ollama receives a JSON Schema for the output;
  the server derives supporting quotes from the hints, checks grounding and
  procedural-detail limits, and retries malformed JSON once.
- **Focused adversarial tests:** authentication, extra-field/free-text
rejection, staged failure gating, approved-data-only model payload,
redaction of flags, solutions, common credentials and contact details,
prompt-injection text treated as reference data, rejection of known-answer
leakage, paraphrased or unsupported hints, grounded synthesis across all
three hints, refusal to synthesize when three hints are unavailable, explicit
handling of missing approved material, and preservation of paid-hint unlock
requirements.
- **Test command/result:** `uv run python -m pytest -q
tests/plugins/test_hint_assistant.py` — 14 passed. These tests use mocked
Ollama responses; they verify request construction, malformed-JSON retry
behavior, and server-side validation, not live model behavior.
- **Synthetic examples:** a forensics example about file timestamps and a
  cryptography example about key reuse. They are fixtures, not a real challenge
  bank or proof of educational quality.
- **Earlier live synthetic evaluation:** before the verbatim-only output
  constraint, the local `qwen2.5:3b` model was run against synthetic
  forensics, cryptography, and prompt-injection examples. The prior validator
  accepted one of six replies. That result is historical and does not evaluate
  the current prompt or validator. No live evaluation with students or other
  users is claimed.
- **Live quality check:** on "The Ghost In The Vault", the original synthesis
  was a direct recovery procedure. The challenge hints were rewritten to be
  less procedural, and the synthesis request now omits the challenge
  description. A live response passed the grounding and detail checks as a
  13-word conceptual connection, with no command or action language. This is
  one sample, not a reliability guarantee.
- **Evaluation conclusion:** local mocked tests exercise the safety boundaries
  without involving other users. They do not establish live model reliability,
  factuality, or resistance to all answer leakage. The live quality check is
  encouraging but limited; review further outputs before relying on synthesis
  with students.
- **Limitations:** no prompt can guarantee that a generative model never
  hallucinates or reveals a solution. Quote matching and secret checks for the
  synthesis are defense-in-depth, not proof that every sentence is supported.
  Keep hints reviewed, run a live adversarial evaluation before student access,
  and do not place secrets in challenge descriptions or hints.
