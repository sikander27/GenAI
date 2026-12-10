# mini-harness

A ~150-line agent harness, the same idea as Claude Code, running on **local Ollama models**.
It uses only the Python standard library.

## Run it

```bash
python3 harness/agent.py              # uses qwen2.5:3b
python3 harness/agent.py llama3.2:3b  # or any Ollama model that supports tools
```

Try these tasks:
- `list the files here and tell me what this project does` (read-only, runs without asking)
- `count the words in the-verdict.txt` (it will ask permission to run a shell command)
- `create hello.py that prints hello, then run it` (asks permission twice)

## How it works

```
you type a task
   │
   ▼
messages = [system, user]  ──►  POST localhost:11434/api/chat  (model + tool schemas)
   ▲                                  │
   │                       reply has tool_calls?
   │                         │ yes                  │ no
   │                         ▼                      ▼
   │              permission check (risky?)    print answer, done
   │                         ▼
   │              run Python function
   └──── append {"role":"tool", content: result}
```

| Part | Where in `agent.py` | Claude Code equivalent |
|---|---|---|
| Tools | `list_dir`, `read_file`, `write_file`, `run_bash` | Read, Write, Bash ... |
| Tool schemas | `TOOL_SCHEMAS` | JSON schemas sent to the API |
| Permissions | `allowed()` + `RISKY` | allow / ask prompts |
| Agent loop | `run_turn()` | the core loop |
| Context | `messages` list | conversation history |
| Safety limit | `MAX_STEPS` | turn limits |

**The key insight:** the model never runs anything. It only replies with JSON like
`{"name": "read_file", "arguments": {"path": "main.py"}}`. Your Python code decides whether to run
it, runs it, and sends the result back as a new message.

## Ideas to extend it (learning exercises)

1. Add a `grep` tool (search files for text).
2. Stream the output token by token (`"stream": true`).
3. Load a `PROJECT.md` file into the system prompt (like `CLAUDE.md`).
4. Summarize old messages when the list gets long (context compaction).
5. Log every tool call to a file (an audit log).

## Notes

- Small models sometimes call the wrong tool or make up arguments. That's normal; it's why big models
  are used for real agents. `qwen2.5:3b` is the most reliable at tool calls of the models installed.
- `phi4-mini` and `gemma3:4b` may not support Ollama's tool calling; use qwen or llama.
- `run_bash` really runs commands on your PC, so read what you approve.
