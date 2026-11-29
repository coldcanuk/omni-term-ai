# Jumpbox

Run the workspace on another host, or on a host reached through that jumpbox. `sshfs` is required on the jumpbox only for `@target`.

## Stay on this machine

```bash
OMNI_SKIP_JUMPBOX=1 launch-ai-workspace
```

## Workspace on the jumpbox

```bash
omni-config set jumpbox user@jump.example.com
launch-ai-workspace
```

That SSHes to the jumpbox and runs `OMNI_SKIP_JUMPBOX=1 exec launch-ai-workspace` there. It does not sshfs-mount the jumpbox hostname.

## Target behind the jumpbox

```bash
launch-ai-workspace @production-server
```

The jumpbox must already be set. The launcher SSHes there, mounts `production-server:/` with `sshfs` as one quoted argument, and starts the workspace in that mount. A failed mount aborts. An empty `@` is refused.
