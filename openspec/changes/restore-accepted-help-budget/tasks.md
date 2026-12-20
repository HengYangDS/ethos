# Tasks

## 1. Help payload budget

- [ ] 1.1 Raise `PAYLOAD_BUDGETS["help"]` to 64 KiB with the measured note and add the
      `CHANGELOG.md` entry. Done when the catalog help test passes, showing
      `ethos lane --help --json` prints its commands without a `bound` key, and Prettier accepts
      the changed Markdown.
