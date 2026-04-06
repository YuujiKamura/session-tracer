"""List active Claude Code sessions with their latest topic."""
import json, os, glob, sys
from datetime import datetime

sessions_dir = os.path.expanduser("~/.claude/projects/C--Users-yuuji")
current_session = sys.argv[1] if len(sys.argv) > 1 else ""

files = glob.glob(os.path.join(sessions_dir, "*.jsonl"))
files.sort(key=lambda f: os.path.getmtime(f), reverse=True)

for fpath in files[:10]:
    sid = os.path.basename(fpath).replace(".jsonl", "")
    mtime = datetime.fromtimestamp(os.path.getmtime(fpath))
    age = (datetime.now() - mtime).total_seconds()
    if age > 86400:  # skip older than 24h
        continue
    is_me = "(me)" if sid == current_session else ""

    # Collect last N real user messages
    recent = []
    with open(fpath, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                obj = json.loads(line)
                msg = obj.get("message", {})
                if not isinstance(msg, dict):
                    continue
                content = msg.get("content", "")
                role = msg.get("role", "")
                if role == "user" and isinstance(content, str) and len(content) > 10:
                    if "<system-reminder>" in content or "<command" in content or "<local-command" in content or "<task-notification>" in content:
                        continue
                    recent.append(content[:80].replace("\n", " "))
                    if len(recent) > 5:
                        recent.pop(0)
            except:
                pass

    print(f"\n{mtime.strftime('%H:%M')} {sid[:8]}.. {is_me}")
    for msg in recent:
        print(f"  > {msg}")
