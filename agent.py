import json
from openai import OpenAI
from pathlib import Path
import subprocess
import stat
import os
from dotenv import load_dotenv

load_dotenv("api.env")

client = OpenAI(api_key=os.getenv("OPENROUTER_API_KEY"), base_url="https://openrouter.ai/api/v1")
Model = "openrouter/free"

SystemPrompt = """You are a cheerful coding agent running in user's terminal. You can list files, read files, write files, and run shell commands. Use your tools to complete the user's task, then breiefly summarize the results."""

WORKSPACE = Path("./workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)

def get_safe_path(path):
  target = (WORKSPACE / path).resolve()
  if not target.is_relative_to(WORKSPACE):
    return None
  return target


def list_files(path="."):
  target = get_safe_path(path)
  if target is None:
    return "Error: Access denied. Path must stay inside workspace."
  if not target.exists():
    return f"Error: Directory '{path}' does not exist."
  if not target.is_dir():
    return f"Error: '{path}' is not a directory."

  try:
    files = []
    for f in target.iterdir():
      if f.is_dir():
        files.append(f.name + "/")
      else:
        files.append(f.name)

    files.sort()
    if not files:
      return "(Directory is empty)"
    return "\n".join(files)

  except PermissionError:
    return "Error: Permission denied."
  except Exception as e:
    return f"Error while listing files: {e}"

def read_file(path):
    target = get_safe_path(path)
    if target is None:
        return "Error: Access denied. Path must stay inside workspace."

    if not target.exists():
        return f"Error: File '{path}' does not exist."
    if target.is_dir():
        return f"Error: '{path}' is a directory, not a file."
    if not stat.S_ISREG(target.stat().st_mode):
        return f"Error: '{path}' is not a regular file."
    try:
        with open(target, "r", encoding="utf-8") as f:
            return f.read()
    except PermissionError:
        return "Error: Permission denied."
    except UnicodeDecodeError:
        return f"Error: File '{path}' is not a valid UTF-8 text file."
    except Exception as e:
        return f"Error reading file: {e}"
    

def write_file(path, content):
    target = get_safe_path(path)
    if target is None:
        return "Error: Access denied. Path must stay inside workspace."
    if target.exists():
        if target.is_dir():
            return f"Error: '{path}' is a directory, not a file."
        if not stat.S_ISREG(target.stat().st_mode):
            return f"Error: '{path}' is not a regular file."
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File '{path}' written successfully."
    except PermissionError:
        return "Error: Permission denied."
    except Exception as e:
        return f"Error writing file: {e}"
    

def run_command(command):
    timeout = 30
    try:
        answer = input(f"Run command '{command}'? (y/n): ")
        if answer.lower().strip() != "y":
            return "Command execution canceled."
        result = subprocess.run(command, cwd=WORKSPACE, shell=True, capture_output=True, text=True, timeout=timeout)
        parts = []
        if result.stdout:
            parts.append(result.stdout.strip())
        if result.stderr:
            parts.append(result.stderr.strip())
        if not parts:
            return f"(No output, Return code: {result.returncode})"
        if result.returncode != 0:
            parts.append(f"(Return code: {result.returncode})")
        return "\n".join(parts)
    except subprocess.TimeoutExpired:
        return f"Error: Command '{command}' timed out after {timeout} seconds."
    except Exception as e:
        return f"Error running command: {e}"

TOOLS = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
}


TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List the files in a directory. Folders end with /.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Directory to list, e.g. '.'"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a text file and return its contents.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path of the file to read"},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Create or overwrite a text file with the given content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path of the file to write"},
                    "content": {"type": "string", "description": "Full contents of the file"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Run a shell command and return its output. The user approves it first.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "The shell command to run"},
                },
                "required": ["command"],
            },
        },
    },
]


def run_tool(tool_call):
    name = tool_call.function.name
    if name not in TOOLS:
        return f"Error: Tool '{name}' is not available."
    try:
        args = json.loads(tool_call.function.arguments)
        result = TOOLS[name](**args)
        return result
    except Exception as e:
        return f"Got an error executing {name}: {e}"

def run_agent(messages):
    while True:
        response = client.chat.completions.create(
                model=Model,
                messages=messages,
                tools=TOOL_SCHEMAS,
            )

        message = response.choices[0].message

        if not message.tool_calls:
            messages.append({"role": "assistant", "content": message.content or ""})
            reply = message.content or "(No response)"
            return reply

        messages.append({
            "role": "assistant",
            "content": message.content or "Calling tools...",
            "tool_calls": [tc.model_dump() for tc in message.tool_calls],
        })

        for tool_call in message.tool_calls:
            try:
                args = json.loads(tool_call.function.arguments)
                print(f"[Running {tool_call.function.name}({args})...]")
                result = run_tool(tool_call)
            except Exception as e:
                result = f"Got an error executing {tool_call.function.name}: {e}"

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result) or "(File is empty)",
            })

def main():
    messages = [{"role": "system", "content": SystemPrompt}]
    print("Agent ready. Type 'exit' or 'quit' to stop.")
    while True:
        user_input = input("User: ")
        if user_input.strip().lower() in ("exit", "quit"):
            print("See you next time.")
            break
        messages.append({"role": "user", "content": user_input})
        reply = run_agent(messages)
        print(f"Agent: {reply}")

if __name__ == "__main__":
    main()