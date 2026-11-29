# Workspace

How Omni Term AI starts a session and what runs inside it. Checked against `launch-ai-workspace`, `lib/omni.sh`, `tmux.conf`, `omni-ceci-detect`, `omni-watch-row`, and `omni-watch-move`.

The launch path is [docs/graph/workspace-launch.mmd](../graph/workspace-launch.mmd). Secret backends are [docs/graph/key-backends.mmd](../graph/key-backends.mmd). The watch row is [docs/graph/watch-row.mmd](../graph/watch-row.mmd).

## Home and socket

`OMNI_TERM_AI_HOME` is the share directory. The launcher sources `lib/boot.sh` next to itself when that file exists, otherwise the packaged `lib/omni.sh`. Tmux uses the dedicated socket `omni-term-ai`. Neovim uses `NVIM_APPNAME=omni-term-ai`. Neither replaces the user's default tmux server nor `~/.config/nvim`.

First launch links `init.lua`, `lua/`, and `lazy-lock.json` from the packaged `nvim-config/` into `~/.config/omni-term-ai`. A leftover symlink at that path is removed first.

## Config

`~/.config/omni-term-ai/config` is parsed as literal `KEY=VALUE` lines. It is never sourced. Defaults when a key is missing: left harness `agy`, right harness `grok`, FIM engine `native`, FIM provider `deepseek`. Invalid harness names are reported at launch, not replaced.

Keys: `OMNI_LEFT_HARNESS`, `OMNI_RIGHT_HARNESS`, `OMNI_JUMPBOX`, `OMNI_FIM_ENGINE`, `OMNI_FIM_PROVIDER`, `OMNI_AZURE_ENDPOINT`, `OMNI_AZURE_DEPLOYMENT`.

## Launch

`launch-ai-workspace` with no session name uses `ai-session`. With no config file and a tty, it runs the sibling `omni-config` before any `PATH` lookup.

Jumpbox:

- No args and a jumpbox set: `ssh -t` to that host and `OMNI_SKIP_JUMPBOX=1 exec launch-ai-workspace`.
- `@target`: SSH to the jumpbox, `sshfs` that target as one quoted argument, then start the workspace in the mount. A failed mount aborts.
- `OMNI_SKIP_JUMPBOX=1` stays on this host.

An existing session offers attach, kill, rename, or quit. A new session validates both harness binaries, then creates:

1. Window `Command Center`: vertical split, then a horizontal split of the top pane. Pane 0 runs the left harness, pane 1 the right, pane 2 a shell. Pane titles are the harness names.
2. Window `Editor`: `nvim -c "Neotree show"`.

Then it injects secrets into the tmux session environment and attaches. `omni-ceci-detect` starts once per session in the background.

## Harnesses

| Config name | Binary | Pane command | Secret name | Env |
| --- | --- | --- | --- | --- |
| grok | `grok` | `grok` | `xai` | `XAI_API_KEY` |
| agy | `agy` | `agy` | `gemini` | `GEMINI_API_KEY` |
| copilot | `copilot` | `copilot` | `github` | `GH_TOKEN` and `GITHUB_TOKEN` |
| claude | `claude` | `claude` | `anthropic` | `ANTHROPIC_API_KEY` |
| codex | `codex` | `codex` | `openai` | `OPENAI_API_KEY` |
| deepseek | `dsh` | `dsh web --no-open` | `deepseek` | `DEEPSEEK_API_KEY` |

A missing binary prints the install hint from `omni_harness_install_hint` and exits.

## Secrets

`omni-secret` stores and fetches named keys. A stored value replaces the environment variable. A missing secret is not written as an empty string. `omni-exec` injects stored keys into a child process the same way.

Backend order, unless `OMNI_SECRET_BACKEND` is set: `secret-tool` (skipped on WSL when the session bus is down), macOS `security`, `pass`, then a mode-0600 file under `~/.config/omni-term-ai/secrets/`.

Azure FIM also needs `azure-endpoint` and `azure-deployment` in config. Those are not secrets. The launcher copies `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, and `AZURE_OPENAI_DEPLOYMENT` into the session when they have values.

## FIM

The Editor plugin `nvim-config/lua/omni_fim.lua` calls a Fill-In-The-Middle endpoint. Provider is `OMNI_FIM_PROVIDER`: `deepseek`, `openai`, or `azure`. Tab accepts ghost text. Ctrl-e dismisses it. A stale response does not paint.

Bash FIM is optional. `. "$(omni-config home)/lib/omni-bash.sh"` binds Ctrl-F. That needs `python3`. The model's text is inserted, never `eval`'d. Sourcing the file does not change `NVIM_APPNAME` unless `OMNI_USE_NVIM_CONFIG=1`.

## Watch row

Prefix+Shift+W runs `omni-watch-row` on the current pane: a 24-row band (25 when `pane-border-status` is on) and an 80-column watch pane. The watch command is `OMNI_WATCH_CMD`, or `ceci status --work-dir … --watch` when `ceci` is on `PATH` and `OMNI_CECI_WORK_DIR` is set.

`omni-ceci-detect` scans pane text for a line that contains both `/cecicela` and `--watch`. A `--work-dir` on that line is the work directory. It then calls `omni-watch-row` on that pane. Prefix+Alt+h/j/k/l runs `omni-watch-move`.
