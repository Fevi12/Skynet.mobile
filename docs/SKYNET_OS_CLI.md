# SKYNET OS CLI — Linux and Termux

The local command-line control plane is standard-library Python and does not start a daemon or open a network port.

## Inspect the system

```sh
python -m skynet_core.os_cli status
python -m skynet_core.os_cli mesh-policy
python -m skynet_core.os_cli adaptive status
python -m skynet_core.os_cli adaptive history
```

## Give explicit feedback

The four input signals must each be between 0 and 1:

```sh
python -m skynet_core.os_cli adaptive feedback \
  --features '{"relevance":0.9,"confidence":0.8,"freshness":0.7,"priority":0.6}' \
  --rating 0.9
```

## Propose, review and roll back a change

After at least five feedback examples, SKYNET evaluates a candidate against held-out examples:

```sh
python -m skynet_core.os_cli adaptive propose
```

A proposal does not activate itself. Inspect the candidate output, then approve it explicitly:

```sh
python -m skynet_core.os_cli adaptive approve PROPOSAL_UUID --reviewer owner
```

If a new policy performs poorly, restore a known version as a new version:

```sh
python -m skynet_core.os_cli adaptive rollback 1 --reviewer owner
```

## Local data and safety

- Default database: `~/.local/share/skynet/adaptive.sqlite3` (or `$XDG_DATA_HOME/skynet/adaptive.sqlite3`).
- The CLI creates the containing directory with owner-only permissions where supported and attempts to set the database to mode `0600`.
- Use `--db /path/to/test.sqlite3` for a separate test database.
- Feedback and policy history are append-only. Policy versions cannot be edited or deleted through the engine.
- The CLI does not execute arbitrary shell commands, control Android, or start a mesh listener.
- Network transport remains disabled; see [private mesh policy](SKYNET_PRIVATE_MESH_POLICY.json).
