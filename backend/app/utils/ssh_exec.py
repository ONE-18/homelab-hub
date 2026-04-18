import os
import io
import paramiko


def _get_ssh_client():
    host = os.environ.get("SSH_HOST")
    if not host:
        raise RuntimeError("SSH_HOST environment variable is not set")
    port = int(os.environ.get("SSH_PORT", "22"))
    user = os.environ.get("SSH_USER")
    if not user:
        raise RuntimeError("SSH_USER environment variable is not set")

    password = os.environ.get("SSH_PASSWORD")
    pkey_data = os.environ.get("SSH_PRIVATE_KEY")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    if pkey_data:
        pkey_file = io.StringIO(pkey_data)
        try:
            key = paramiko.RSAKey.from_private_key(pkey_file)
        except Exception:
            # try ed25519
            pkey_file.seek(0)
            key = paramiko.Ed25519Key.from_private_key(pkey_file)
        client.connect(hostname=host, port=port, username=user, pkey=key, timeout=10)
    else:
        if password is None:
            raise RuntimeError("Either SSH_PRIVATE_KEY or SSH_PASSWORD environment variable must be set")
        client.connect(hostname=host, port=port, username=user, password=password, timeout=10)

    return client


def run_remote_command(command, timeout=None):
    """Run `command` on the remote host using SSH credentials from env vars.

    Returns a dict: {"exit_code": int, "stdout": str, "stderr": str}
    """
    client = None
    try:
        client = _get_ssh_client()
        stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
        out = stdout.read().decode(errors="replace")
        err = stderr.read().decode(errors="replace")
        rc = stdout.channel.recv_exit_status()
        return {"exit_code": rc, "stdout": out, "stderr": err}
    finally:
        if client:
            client.close()
