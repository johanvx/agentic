# Working through an existing SSH pane

Choose this route when the user wants to reuse an already-authenticated SSH shell, especially if opening another connection would require MFA or a jump host. This route controls terminal input and reads its rendered text; it does **not** redirect the agent's local file tools to the remote machine. Follow the permission policy in [SKILL.md](../SKILL.md) before sending commands.

## Locate and verify one pane

When the agent runs inside the user's tmux server (and outside a socket-blocking sandbox), ordinary `tmux` commands use that server. If the server is non-default or not visible, check whether sandboxed execution is hiding the socket, or ask the user for its socket path (`tmux -S /path/to/socket ...`) or socket **name** (`tmux -L name ...`). Use the same selector on **every** command; `-L` does not accept the path used with `-S`. Do not start a private socket to find windows in the user's existing server.

```sh
tmux list-panes -a -F '#{pane_id} #{session_name}:#{window_index}.#{pane_index} #{pane_current_command} #{pane_title}'
```

Ask the user which pane may be inspected, then substitute its ID for `%7` in the examples below. Never assume the SSH window is `:0.0` or that `pane_current_command` alone proves the remote identity. After the user confirms the pane, inspect it:

```sh
tmux capture-pane -p -J -t '%7' -S -80
```

If its recent output shows a prompt ready for a shell command, send a small read-only identity check:

```sh
tmux send-keys -t '%7' -l -- 'hostname; id -un; pwd'
tmux send-keys -t '%7' Enter
tmux capture-pane -p -J -t '%7' -S -80
```

Verify the observed hostname and user with the user before broader operations. Check that the pane still belongs to the same session/connection each time. Never type into the agent's own pane, a pager, a running editor, a password prompt, or an unclear shell state. An SSH reconnect invalidates the previous target binding and any routine-write permission.

## Read text and recognize new output

For small text, send a read-only command literally with `send-keys -l`, send `Enter` separately, then capture bounded recent history. Use command quoting appropriate to the **remote** shell and file names. The pane can echo the command, wrap/truncate long output, and contain old history or terminal control effects; inspect it rather than assuming capture is a complete file or a successful command.

For a simple one-line shell command, append a fresh completion marker to the **same line** before sending it. For example, replace the pane and token below for each invocation:

```sh
tmux send-keys -t '%7' -l -- 'pwd; printf "\n%s%s\n" "__AGENT_DONE_" "run-91dca60e"'
tmux send-keys -t '%7' Enter
tmux capture-pane -p -J -t '%7' -S -80
```

Poll the same pane for `__AGENT_DONE_run-91dca60e` with a bounded timeout, following these rules:

- **Split the typed marker:** Splitting the token across two `printf` arguments ensures that matching the joined output cannot accidentally match the echoed command line.
- **Use a fresh token every time:** Generate a new hard-to-guess token per command, and never match a generic shell prompt or text from old scrollback.
- **Do not equate the marker with success:** The marker proves only that the shell reached `printf`, **not** that the preceding command succeeded. This pattern was tested in a local fish pane, and shells or interactive programs can behave differently.
- **Stop on anomalies:** If the marker does not appear or the shell asks for input, stop and ask instead of sending more commands blindly.

Follow these boundaries for writes and larger transfers:

- **Preview and verify every write:** Show the exact text to be sent (including any marker or wrapper) and obtain approval under the current session policy. Afterward, run an appropriate read-only verification.
- **Switch transports when precision matters:** If an exact exit status, complete file contents, binary data, or a large transfer is needed, propose a direct SSH/SFTP transfer or a remote agent process instead of scraping a pane. Ask before switching away from the existing pane.
- **Protect secrets on timeout:** Never print an entire pane capture after a timeout, because it may contain credentials or other sensitive output.
