"""Read only the reset time and usage percentages. Never store an account or token."""

import json, os, subprocess, time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def snapshot():
    env = {
        k: v
        for k, v in os.environ.items()
        if k in ("PATH", "HOME", "CODEX_HOME", "LANG", "SSL_CERT_FILE", "SSL_CERT_DIR")
    }
    messages = [
        dict(method="initialize", id=1, params=dict(clientInfo=dict(name="editorial", version="1.0"))),
        dict(method="initialized"),
        dict(method="account/rateLimits/read", id=2, params={}),
    ]
    try:
        import selectors

        with subprocess.Popen(
            ["codex", "app-server"],
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0,
        ) as proc:
            try:
                with selectors.DefaultSelector() as poll:
                    poll.register(proc.stdout, selectors.EVENT_READ)
                    proc.stdin.write((json.dumps(messages[0]) + "\n").encode())
                    end = time.monotonic() + 14
                    pending = b""
                    while time.monotonic() < end and poll.select(max(0, end - time.monotonic())):
                        chunk = os.read(proc.stdout.fileno(), 65536)
                        if not chunk:
                            break
                        pending += chunk
                        while b"\n" in pending:
                            line, pending = pending.split(b"\n", 1)
                            r = json.loads(line)
                            if r.get("id") == 1:
                                for msg in messages[1:]:
                                    proc.stdin.write((json.dumps(msg) + "\n").encode())
                            if r.get("id") == 2:
                                return (r.get("result") or {}).get("rateLimits", {})
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
    except (OSError, ValueError, TypeError):
        pass
    return {}


def deadline(limits, zone="America/Sao_Paulo"):
    windows = [limits.get(k) or {} for k in ("primary", "secondary")]
    resets = [
        w["resetsAt"]
        for w in windows
        if (w.get("usedPercent") or 0) >= 100 and (w.get("resetsAt") or 0) > time.time()
    ]
    if not resets:
        return None, ""
    at = datetime.fromtimestamp(max(resets) + 60, timezone.utc)
    usage = " · ".join(
        f"{w['windowDurationMins'] // 60}h {w['usedPercent']}%"
        for w in windows
        if w.get("windowDurationMins") and "usedPercent" in w
    )
    return (
        at.isoformat(),
        f"Codex em pausa. {usage}. Nova verificação em {at.astimezone(ZoneInfo(zone)):%d/%m às %H:%M}.",
    )
