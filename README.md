# Deterministic LLM Classifier (Lesson 1)

This repository contains a **minimal but deliberately engineered LLM classifier** used to learn and demonstrate a core AI‑engineering principle:

> **Large Language Models are not functions.  
> If you want deterministic behaviour, you must enforce it.**

This script is the outcome of *Lesson 1* in my AI engineering learning path.

---

## What this script does

The script implements a **message triage classifier** using the OpenAI Responses API.

Given a short piece of user text, it classifies it into exactly one of three labels:

- `ACTION_REQUIRED` — urgent or human‑action required  
- `INFORMATIONAL` — a non‑urgent question or request  
- `IGNORE` — acknowledgements, spam, or non‑actionable input  

It then **runs the same input 10 times** and asserts that the output is stable.

---

## Why this exists (the real point)

This is **not** about prompt engineering.

It exists to demonstrate and test:

- how sampling parameters (`temperature`, `top_p`) affect behaviour
- how schema enforcement works (and where it breaks)
- why LLM calls are *probabilistic generators*, not functions
- how undefined behaviour surfaces under higher temperature
- why validation and assumptions matter more than prompts

In short:  
**this is TDD for AI systems**.

---

## Key design decisions

### 1. Explicit decision scope
The model is *not* asked to “be helpful”.
It is constrained to a **single decision task**.

```text
You are a message triage classifier.
```

---

### 2. Strict output contract
The model must output **valid JSON** matching this schema:

```json
{
  "label": "ACTION_REQUIRED | INFORMATIONAL | IGNORE"
}
```

- No extra keys
- No prose
- No explanations

Schema enforcement is done at the API level, not via prompting.

---

### 3. Sampling parameters are intentional

```python
temperature = 2
top_p = 1
```

This is **deliberate**.

The script is designed to show that:
- higher temperature increases *structural deviation*
- schema enforcement is strong, but not magic
- multiple outputs can occur in a single response
- naive parsing assumptions will break

Running this at `temperature = 0` will usually pass silently.  
Running it hot exposes failure modes you must design for.

---

### 4. Determinism is tested, not assumed

For each test input, the script:

- runs the same request **10 times**
- collects the labels
- asserts that exactly one unique label exists

```python
assert len(unique) == 1, f"Non-deterministic labels: {unique}"
```

If this assertion fails, that is **useful signal**, not a bug.

---

## Example test cases

The test set intentionally includes:

- clear, unambiguous inputs
- borderline acknowledgements
- spam
- short, low‑signal text

```python
tests = [
    "Please reply ASAP, I can’t access my account.",
    "Can you tell me your opening hours?",
    "lol ok",
    "My order hasn’t arrived and I’m travelling tomorrow.",
    "Thanks!",
    "BUY CHEAP CRYPTO NOW!!!",
]
```

These cases exist to **surface policy gaps**, not to “trick” the model.

---

## Environment setup

### Requirements
- Python 3.10+
- OpenAI Python SDK
- python‑dotenv

### Environment variables

```bash
OPENAI_API_KEY=sk-...
MODEL_NAME=gpt-4.1-mini
```

---

## How to run

```bash
python classifier.py
```

If a test fails, the script will raise an exception instead of silently continuing.

---

## What this is *not*

This is **not**:
- a production classifier
- a prompt‑engineering demo
- a general NLP solution

It is a **learning artefact** designed to make failure modes obvious.

---

## The core lesson

> **LLMs are unreliable by default.  
> Reliable systems wrap them until they behave like functions.**

That means:
- constraints
- contracts
- validation
- retries
- explicit assumptions

Once you accept that, AI stops feeling magical — and starts feeling like engineering.

---

## Next steps

Future lessons build on this by adding:

- retry strategies
- majority voting
- abstention / `NONE` paths
- routing and tool selection
- separation of decision vs generative paths

This repository captures the foundation those systems depend on.
