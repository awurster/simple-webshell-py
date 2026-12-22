"""Consent-based local fixture sender. Does not interpret instructions or inspect host."""

from getpass import getpass
import http.client
import json

from .protocol import HOST, PORT, VERSION, MAX_REPLY_BYTES, MAX_EVENTS, SCENARIOS


class LabError(Exception):
    pass


def exchange(token, kind, scenario=None, *, port=PORT):
    if (kind not in ("start", "scenario", "stop")
            or (kind == "scenario" and scenario not in SCENARIOS)
            or (kind != "scenario" and scenario is not None)):
        raise LabError("Unsupported local action")
    if len(token) != 32 or not token.isascii() or not all(c.isalnum() or c in "_-" for c in token):
        raise LabError("Invalid local token")
    message = {"v": VERSION, "type": kind}
    if scenario is not None:
        message["id"] = scenario
    # Native stdlib HTTPConnection, fixed loopback only; no redirects or proxy.
    conn = http.client.HTTPConnection(HOST, port, timeout=4)
    try:
        conn.request("POST", "/v1/session", json.dumps(message), {
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
        })
        response = conn.getresponse()
        data = response.read(MAX_REPLY_BYTES + 1)
        if response.status != 200:
            raise LabError("Lab rejected request (status " + str(response.status) + ").")
        if len(data) > MAX_REPLY_BYTES:
            raise LabError("Invalid acknowledgment")
        ack = json.loads(data)
        expected = "stopped" if kind == "stop" else "active"
        if (not isinstance(ack, dict) or set(ack) != {"v", "status", "accepted", "events"}
                or type(ack["v"]) is not int or ack["v"] != VERSION or ack["status"] != expected
                or type(ack["accepted"]) is not int or not 1 <= ack["accepted"] <= len(SCENARIOS) + 2
                or type(ack["events"]) is not int or not 1 <= ack["events"] <= MAX_EVENTS):
            raise LabError("Invalid acknowledgment")
        return ack
    except (OSError, http.client.HTTPException, ValueError, UnicodeError, RecursionError):
        raise LabError("Local exchange failed; check the server and token.") from None
    finally:
        conn.close()


def show(ack):
    print(f"ACK · {ack['status']} · {ack['accepted']} accepted messages · {ack['events']} synthetic events")


def main():
    print("ShellLab · local synthetic telemetry client")
    print("Sends fixed scenario selections to 127.0.0.1 only. No host inspection or commands.")
    if input("Connect to your local lab? [y/N] ").strip().lower() != "y":
        return
    token = getpass("Client token from your local server: ").strip()
    active = False
    try:
        show(exchange(token, "start"))
        active = True
        choices = list(SCENARIOS)
        while True:
            print("\n" + "\n".join(f"{i}. {SCENARIOS[key][0]}" for i, key in enumerate(choices, 1)))
            print("Q. Stop session")
            choice = input("Select scenario: ").strip().lower()
            if choice == "q":
                break
            if choice not in ("1", "2", "3"):
                print("Choose a listed scenario.")
                continue
            try:
                show(exchange(token, "scenario", choices[int(choice) - 1]))
            except LabError as exc:
                print(str(exc))
    except LabError as exc:
        print(str(exc))
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        if active:
            try:
                show(exchange(token, "stop"))
            except LabError:
                print("No stop acknowledgment; the local server expires automatically.")
        print("Client stopped.")


if __name__ == "__main__":
    main()
