# nagi-pre-commit

A [pre-commit](https://pre-commit.com/) hook for [nagi SQL](https://github.com/nagi-sql/nagi-sql).

Distributed as a standalone repository to enable installing nagi SQL via prebuilt wheels from
[PyPI](https://pypi.org/project/nagi-sql/).

Mirrored nagi SQL [`v0.1.1`](https://pypi.org/project/nagi-sql/0.1.1/).

### Installation

To run `nagi format`, add the following to your `.pre-commit-config.yaml`:

```yaml
repos:
- repo: https://github.com/nagi-sql/nagi-pre-commit
  rev: v0.1.1
  hooks:
    - id: nagi-format
```

To run `nagi lint`, add the following instead:

```yaml
repos:
- repo: https://github.com/nagi-sql/nagi-pre-commit
  rev: v0.1.1
  hooks:
    - id: nagi-lint
```

Extra CLI flags can be passed with `args`, for example `--error-on-warnings`:

```yaml
repos:
- repo: https://github.com/nagi-sql/nagi-pre-commit
  rev: v0.1.1
  hooks:
    - id: nagi-format
    - id: nagi-lint
      args: ["--error-on-warnings"]
```

To use it with [prek](https://github.com/j178/prek), add this to your `prek.toml`:
```toml
[[repos]]
repo = "https://github.com/nagi-sql/nagi-pre-commit"
rev = "v0.1.1"
hooks = [
  { id = "nagi-format" },
  { id = "nagi-lint" },
]
```

## License

[nagi SQL Commercial License](https://raw.githubusercontent.com/nagi-sql/nagi-sql/refs/heads/main/LICENSE)

These hooks are released under the [MIT License](LICENSE).
