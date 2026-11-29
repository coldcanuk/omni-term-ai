# First run

Store API keys, pick harnesses, launch the workspace.

## Keys

```bash
omni-secret store xai
omni-secret store deepseek
```

Names: `xai`, `deepseek`, `anthropic`, `openai`, `github`, `gemini`, `azure`. A name you never stored is left unset so a browser login or an ambient token still works.

On WSL, `secret-tool` is used only when the session bus is up. Otherwise `pass` or a mode-0600 file under `~/.config/omni-term-ai/secrets/` is used. See [WINDOWS_WSL.md](../../WINDOWS_WSL.md).

## Config

First launch with a tty runs `omni-config` from the same install directory as the launcher.

```bash
omni-config          # wizard: left, right, jumpbox
omni-config list     # harnesses and install hints
omni-config set left grok
omni-config set right claude
```

## Launch

```bash
launch-ai-workspace
```

Socket `omni-term-ai`. Editor uses `NVIM_APPNAME=omni-term-ai`. Prefix is Ctrl+b. Prefix+e switches Command Center and Editor. Prefix+Space is the scratch popup. Prefix+Shift+W opens a watch row.
