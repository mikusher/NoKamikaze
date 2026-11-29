"""Bound a local POSIX CLI process; not a sandbox or a provider budget."""
import os
import selectors
import signal
import subprocess
import tempfile
import time

MAX_TRACE_BYTES = 16 * 1024 * 1024


def capture(command, prompt, cwd, directory, timeout, max_bytes=MAX_TRACE_BYTES):
    if os.name != "posix" or timeout <= 0 or max_bytes <= 0:
        raise ValueError("positive limits and POSIX required")
    start = time.monotonic()
    deadline = start + timeout
    status = "launch_error"
    with tempfile.TemporaryFile() as source, (directory / "events.jsonl").open("xb") as out, (directory / "stderr.log").open("xb") as err:
        source.write(prompt.encode("utf-8"))
        source.seek(0)
        try:
            proc = subprocess.Popen(command, cwd=cwd, stdin=source, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, start_new_session=True)
        except OSError:
            return None, status, time.monotonic() - start
        remaining = max_bytes
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(proc.stdout, selectors.EVENT_READ, out)
                selector.register(proc.stderr, selectors.EVENT_READ, err)
                while selector.get_map():
                    left = deadline - time.monotonic()
                    if left <= 0:
                        status = "timeout"
                        break
                    for key, _ in selector.select(left):
                        chunk = os.read(key.fd, min(65536, remaining + 1))
                        if not chunk:
                            selector.unregister(key.fileobj)
                            continue
                        key.data.write(chunk[:remaining])
                        if len(chunk) > remaining:
                            status = "output_limit"
                            break
                        remaining -= len(chunk)
                    if status == "output_limit":
                        break
                else:
                    try:
                        proc.wait(timeout=max(0, deadline - time.monotonic()))
                        status = "exited" if proc.returncode == 0 else "process_error"
                    except subprocess.TimeoutExpired:
                        status = "timeout"
        except KeyboardInterrupt:
            status = "interrupted"
        finally:
            if status not in ("exited", "process_error"):
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            proc.stdout.close()
            proc.stderr.close()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                status = "termination_unconfirmed"
        return proc.returncode, status, time.monotonic() - start


def repetition_warnings(events):
    """Advisory only: consecutive identical failed command receipts, not proof of a loop."""
    previous, count, warnings = None, 0, []
    for index, event in enumerate(events):
        if event.get("type") != "item.completed":
            continue
        item = event.get("item")
        if not isinstance(item, dict):
            previous, count = None, 0
            continue
        if item.get("type") == "reasoning" or item.get("type") == "agent_message":
            continue
        code = item.get("exit_code")
        command = item.get("command")
        output = item.get("aggregated_output")
        if (item.get("type") != "command_execution" or type(code) is not int or code == 0
                or not isinstance(command, str) or not isinstance(output, str)):
            previous, count = None, 0
            continue
        signature = (command, code, output)
        count = count + 1 if signature == previous else 1
        previous = signature
        if count == 2:
            warnings.append({"kind": "repeated_failed_command", "event_index": index})
    return warnings
