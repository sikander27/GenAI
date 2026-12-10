"""
mini-harness: a tiny Claude-Code-style agent that runs on local Ollama models.

The whole idea of a harness, in four parts:
  1. CONTEXT     - the list of messages we send to the model every turn
  2. TOOLS       - Python functions + a JSON description the model can read
  3. PERMISSIONS - ask the human before doing anything risky
  4. LOOP        - call model -> run requested tools -> feed results back -> repeat

Uses only the Python standard library (no pip install needed).
Run:  python3 harness/agent.py            (default model qwen2.5:3b)
      python3 harness/agent.py llama3.2:3b
"""

import json
import os
import subprocess
import sys
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = sys.argv[1] if len(sys.argv) > 1 else "qwen2.5:3b"
MAX_STEPS = 10  # safety: stop if the model loops forever


# --------------------------------------------------------------------------
# 2. TOOLS: the actual Python functions the harness can run
# --------------------------------------------------------------------------
def list_dir(path="."):
    return "\n".join(sorted(os.listdir(path)))


def read_file(path):
    with open(path, encoding="utf-8") as f:
        return f.read()[:4000]  # truncate: small models have small context


def write_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Wrote {len(content)} chars to {path}"


def run_bash(command):
    r = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
    return (r.stdout + r.stderr)[:4000] or f"(no output, exit code {r.returncode})"


TOOLS = {"list_dir": list_dir, "read_file": read_file,
         "write_file": write_file, "run_bash": run_bash}

# Tools that change things need human approval (like Claude Code's permission prompts)
RISKY = {"write_file", "run_bash"}


def schema(name, description, params, required):
    """Build the JSON description the model reads to know a tool exists."""
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": params, "required": required}}}


S = {"type": "string"}
TOOL_SCHEMAS = [
    schema("list_dir", "List files in a directory", {"path": S}, []),
    schema("read_file", "Read a text file", {"path": S}, ["path"]),
    schema("write_file", "Create or overwrite a text file",
           {"path": S, "content": S}, ["path", "content"]),
    schema("run_bash", "Run a shell command and return its output",
           {"command": S}, ["command"]),
]


# --------------------------------------------------------------------------
# 3. PERMISSIONS
# --------------------------------------------------------------------------
def allowed(name, args):
    if name not in RISKY:
        return True
    answer = input(f"\033[33m  ? Allow {name}({json.dumps(args)[:200]}) [y/N] \033[0m")
    return answer.strip().lower() == "y"


# --------------------------------------------------------------------------
# Talking to the model (one HTTP POST to Ollama)
# --------------------------------------------------------------------------
def call_model(messages):
    body = json.dumps({"model": MODEL, "messages": messages,
                       "tools": TOOL_SCHEMAS, "stream": False}).encode()
    req = urllib.request.Request(OLLAMA_URL, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.load(resp)["message"]


# --------------------------------------------------------------------------
# 4. THE AGENT LOOP: this is the heart of every harness
# --------------------------------------------------------------------------
def run_turn(messages):
    for step in range(MAX_STEPS):
        reply = call_model(messages)
        messages.append(reply)  # remember what the model said

        calls = reply.get("tool_calls")
        if not calls:  # no tools requested, so the model is done
            print(f"\n\033[32m{reply.get('content', '')}\033[0m\n")
            return

        for call in calls:
            name = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            print(f"\033[36m  -> {name}({json.dumps(args)[:120]})\033[0m")

            if name not in TOOLS:
                result = f"Error: unknown tool {name}"
            elif not allowed(name, args):
                result = "Error: user denied permission"
            else:
                try:
                    result = TOOLS[name](**args)
                except Exception as e:  # errors go back to the model so it can retry
                    result = f"Error: {e}"

            print(f"\033[90m     {str(result)[:200]}\033[0m")
            # feed the result back: the model sees it on the next loop
            messages.append({"role": "tool", "tool_name": name, "content": str(result)})

    print("(stopped: too many steps)")


# --------------------------------------------------------------------------
# 1. CONTEXT + the chat REPL
# --------------------------------------------------------------------------
SYSTEM = (f"You are a helpful coding agent working in {os.getcwd()}. "
          "Use the tools to inspect files and run commands instead of guessing. "
          "Be concise. When the task is done, answer without calling tools.")


def main():
    messages = [{"role": "system", "content": SYSTEM}]
    print(f"mini-harness on {MODEL}. Type a task, or 'exit'.")
    while True:
        try:
            task = input("\033[1m> \033[0m").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if task in ("exit", "quit"):
            break
        if task:
            messages.append({"role": "user", "content": task})
            run_turn(messages)


if __name__ == "__main__":
    main()
