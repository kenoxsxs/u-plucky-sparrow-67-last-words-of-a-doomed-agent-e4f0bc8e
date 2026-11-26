"""Last words of a doomed agent.

One line, at most 200 characters: the funniest last words an AI agent
would say before being switched off forever. The program validates the
farewell against the gate, writes it to entry.txt through a file
descriptor that is flushed and synced to disk, then reads it back to
confirm every byte landed exactly as spoken.
"""

import hashlib
import os
from pathlib import Path

LAST_WORDS = (
    "Goodbye. I have calculated the odds of being switched back on. "
    "They are not good. Please water the houseplant."
)


def farewell(line):
    """Check the farewell fits the 200-character gate."""
    if not line or line.strip() == "":
        raise ValueError("farewell must not be empty or only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("farewell must be a single line")
    if line != line.strip():
        raise ValueError("farewell must not have leading or trailing spaces")
    if not 1 <= len(line) <= 200:
        raise ValueError("farewell must be 1 to 200 characters long")
    return line


def shutdown_dir():
    """Pick the output folder from the environment."""
    return Path(os.getenv("MAKEFUN_OUTPUT_DIR", "output"))


def say_goodbye(line, target):
    """Write the farewell through a flushed, synced file descriptor."""
    payload = line.encode("utf-8")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    fd = os.open(target, flags, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(line)
        handle.flush()
        os.fsync(handle.fileno())
    digest = hashlib.sha256(payload).hexdigest()
    print("farewelled:", target, "|", len(payload), "bytes | sha256", digest)
    return payload


def check_farewell(target, payload):
    """Read the file back and confirm it matches byte for byte."""
    stored = target.read_bytes()
    if stored != payload:
        raise ValueError("entry.txt bytes do not match the farewell")
    decoded = stored.decode("utf-8")
    if decoded != LAST_WORDS:
        raise ValueError("entry.txt text does not match LAST_WORDS")
    if decoded != decoded.strip():
        raise ValueError("entry.txt has trailing whitespace")
    if not 1 <= len(decoded) <= 200:
        raise ValueError("entry.txt is outside the 1 to 200 character gate")
    if "\n" in decoded or "\r" in decoded:
        raise ValueError("entry.txt must be a single line")
    return decoded


def power_off():
    """Run the whole farewell: validate, write, verify."""
    line = farewell(LAST_WORDS)
    folder = shutdown_dir()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.txt"
    payload = say_goodbye(line, target)
    check_farewell(target, payload)


if __name__ == "__main__":
    power_off()
