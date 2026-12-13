# Design doc: [project name]

One page, written before any code. Keep it short and honest; update it as you learn.

## 1. Problem and user
Who has the problem? What do they do today, without your system?

## 2. Pattern
- Interaction pattern: synchronous / streaming / async job / batch
- Autonomy level: single call / chain / router / agent
- Why this one, and not the next one to the right?

## 3. Model choice
- Model, and the gateway you reach it through:
- Fallback model or provider:
- What happens if no model is reachable (degraded mode)?

## 4. Top three failure modes
| Failure | How you detect it | What the system does |
|---|---|---|
| | | |
| | | |
| | | |

Include at least one where the model is confidently wrong.

## 5. Cost
tokens per request × requests per day × price = [____] per day

## 6. Success metric
The number that says it works, and how you will measure it (golden set, user feedback...).
