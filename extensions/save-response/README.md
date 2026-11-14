# Save response

Copy the last assistant response to the system clipboard, or save it to a
file. The default is clipboard, matching Pi's built-in `/copy` but with an
optional file target.

```text
/save-response                     copy to clipboard
/save-response notes.md            save to ./notes.md
/save-response file notes.md       save to ./notes.md
/save-response both notes.md       save and copy
/save-response ~/notes/reply.md    ~ is expanded
```

`ctrl+shift+s` copies the last assistant response without opening the
command line.

Loading:

```sh
pi -e ~/dev/personal/agentic/extensions/save-response
```

Or add the directory to `extensions` in Pi settings. When the Agentic
repository is installed as a Pi package, the conventional `extensions/`
directory is discovered automatically.

The response text is taken from the last assistant message in the current
branch that contains text blocks. Tool calls and thinking blocks are not
copied. The file gets a trailing newline when needed; directory targets get
a timestamped `response-*.md` file.
