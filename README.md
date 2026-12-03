# CTK-Android

**Complementary Threat Knowledge in Federated Android Malware Detection**

CTK-Android studies whether federated collaboration helps detect malware families that are unseen locally but observed by peer clients, separating generic pooling gain from complementary threat-knowledge gain.

## Commands

```bash
uv sync --locked                          # install

uv run ctk-android doctor                 # validate runtime, configuration, data, compute and git state
uv run ctk-android preprocess             # build or reuse preprocessing
uv run ctk-android plan <mode>            # enumerate and validate the runs of one mode
uv run ctk-android smoke                  # small end-to-end check
uv run ctk-android run <experiment>       # run one experiment's configured matrix
uv run ctk-android status                 # completion summary
uv run ctk-android report                 # build the final evidence package

uv run ctk-android campaign               # run the planned matrix
uv run ctk-android temporal-audit         # audit temporal inputs
uv run ctk-android snapshot               # copy uncommitted sources into an isolated workspace
uv run ctk-android provisional-report --evidence <workspace>   # statistics from another workspace's runs
```

Modes: `smoke`, `development`, `confirmatory`, `permutation-control`, `design-studies`, `temporal`. Use `<command> --help` for options.
