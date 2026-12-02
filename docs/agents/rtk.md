# RTK

RTK is an optional command-output filter for coding agents. If available, prefix shell commands with `rtk`:

```sh
rtk git status --short --branch
rtk bun run check
```

Use `rtk proxy <command>` to see unfiltered output when diagnosing a failure. Contributors without RTK can run the same commands without the prefix. Installing RTK is not required to play or contribute.
