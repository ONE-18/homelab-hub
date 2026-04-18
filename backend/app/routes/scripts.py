import os
import json
from flask import Blueprint, jsonify, request
from ..utils.ssh_exec import run_remote_command

bp = Blueprint("scripts", __name__)


def _load_routes():
    """Load SCRIPT_ROUTES env var as JSON mapping name->command/path.

    Example: export SCRIPT_ROUTES='{"reboot":"sudo /sbin/reboot","update":"/usr/local/bin/update.sh"}'
    """
    raw = os.environ.get("SCRIPT_ROUTES", "{}")
    try:
        m = json.loads(raw)
        if not isinstance(m, dict):
            return {}
        return m
    except Exception:
        return {}


SCRIPT_MAP = _load_routes()


def _make_view(command):
    def view():
        data = request.get_json(silent=True) or {}
        # Allow optional args to be appended to command
        args = data.get("args")
        if args:
            if isinstance(args, list):
                appended = " " + " ".join(map(str, args))
            else:
                appended = " " + str(args)
        else:
            appended = ""

        timeout = data.get("timeout")
        try:
            result = run_remote_command(command + appended, timeout=timeout)
            return jsonify({"command": command + appended, **result}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return view


# Dynamically add an endpoint per configured script route
for name, command in SCRIPT_MAP.items():
    endpoint = f"/scripts/{name}"
    view_func = _make_view(command)
    bp.add_url_rule(endpoint, name, view_func=view_func, methods=["POST"])


# Also expose a listing endpoint
@bp.route("/scripts", methods=["GET"])
def list_scripts():
    return jsonify({"routes": list(SCRIPT_MAP.keys())})


# Health/check endpoint to verify SSH connection and remote command execution
@bp.route("/scripts/check-connection", methods=["GET"])
def check_connection():
    """Attempt a simple remote command to verify SSH connection.

    Optional query param `cmd` to run a custom test command (default: echo connection_ok).
    """
    cmd = request.args.get("cmd", "echo connection_ok")
    timeout = request.args.get("timeout")
    try:
        to = int(timeout) if timeout is not None else None
    except Exception:
        to = None

    try:
        result = run_remote_command(cmd, timeout=to)
        return jsonify({"ok": True, "command": cmd, **result}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500
