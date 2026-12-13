# Visualizer (for the presenter)

Runs the real workshop code and shows it working, live, on the projector:
the diagram lights up each function, the code view highlights the line that is
running, and the **Data** panel shows the messages list the model sees.

```bash
python viz/server.py        # then open http://127.0.0.1:8768
```

Only the standard library is needed (plus the repo's own packages).

| Control | What it does |
|---|---|
| **Fake model / Real model** | Fake: `agent/fake_llm.py`, no key. Real: `LLM_*` from your `.env` |
| **Slow / Normal / Fast** | How long each line and each model call stays on screen |
| **Step** | Pause before every node; **Space** goes on |
| **Enter** | Run · **Esc** stop · **?** all shortcuts |

The nine steps follow the slides: the API call, one tool call, the agent loop,
a person says yes, search (RAG), memory, compaction, evals, and the coding agent.

Nothing in `agent/`, `coder/` or `evals/` knows about the visualizer. `server.py`
watches the code with `sys.settrace`, and answers `input()` with a Yes / No dialog.
Every run gets a fresh temporary `.runtime` folder, and the code is reloaded,
so you can edit a file while the server runs and press Enter again.

It runs the code as it is: on the starter (`main`) a step stops at the first
`NotImplementedError`, with the line highlighted. Teams can run it on their own code.

- `server.py`: tracing and the event stream
- `catalog.py`: each step's diagram, example input and code files
- `scenarios.py`: the few lines each step runs
- `ui/`: the page
