# jsonl-studio

Inspect, validate, sample, deduplicate and transform machine-learning JSONL datasets from the terminal.

![CI](https://github.com/piolpro/jsonl-studio/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`jsonl-studio` is a Swiss-army CLI for JSONL data preparation. It focuses on deterministic, auditable operations: schema/key statistics, exact dedupe, stable sampling and simple key projection.

## Features

- Streaming JSONL validation and line-error locations
- Key frequency/type statistics
- Exact dedupe by whole row or selected keys
- Deterministic sampling with a seed
- Projection/transformation to smaller JSONL files

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
jsonl-studio stats train.jsonl
jsonl-studio dedupe train.jsonl --keys instruction output --output deduped.jsonl
jsonl-studio sample train.jsonl --count 1000 --seed 42 --output sample.jsonl
```

By default, transforms skip malformed JSON lines and include an `invalid_rows` count in their JSON summary. Add `--strict` to `dedupe`, `sample`, or `project` to exit with status 1 instead, report the original line numbers on stderr, and leave the output untouched. Blank lines are ignored in either mode.

```bash
jsonl-studio project train.jsonl --keys instruction output --strict --output clean.jsonl
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
