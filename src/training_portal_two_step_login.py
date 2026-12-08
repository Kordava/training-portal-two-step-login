"""Training Portal Two-Step Login."""
import argparse
import json
import sys
from pathlib import Path
import hashlib
import hmac

SALT = b"standalone-training-fixture"
ITERATIONS = 100_000


def digest(password):
    """Hash a synthetic password with the configured training parameters."""
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), SALT, ITERATIONS)


def run(actions):
    """Emulate a one-user challenge flow without contacting an identity provider."""
    expected = digest("notebook")
    challenge = False
    session = None
    results = []
    for step in actions:
        if len(step) == 3 and step[0] == "start":
            challenge, session = False, None
            user, password = step[1:]
            challenge = hmac.compare_digest(digest(password), expected) and user == "trainee"
            status = "challenge" if challenge else "credentials-rejected"
        elif len(step) == 2 and step[0] == "factor":
            if not challenge:
                status = "no-challenge"
            else:
                challenge = False
                if hmac.compare_digest(step[1].encode("utf-8"), b"246810"):
                    status, session = "authenticated", "training-session"
                else:
                    status = "factor-rejected"
        else:
            raise ValueError("expected a start or factor event")
        results.append({"status": status, "session": session})
    return results


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
