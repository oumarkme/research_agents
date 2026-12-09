# Claude Code adds attribution by default

Claude Code appends a `Co-Authored-By` trailer to commits, a "Generated with" line to pull requests, and sometimes a session link. A plugin cannot change settings, so write the commit message without them and tell the user once that they can turn the defaults off in their own `settings.json`:

```json
{ "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
```

Newer Claude Code releases also accept `"attribution": false` to hide all of it; check the current key in the Claude Code settings reference.
