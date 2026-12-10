## 1. Move

- [x] 1.1 Add `css-what: 8.1.0` to `package.json` `overrides` and relock, so `npm ls css-what --package-lock-only` reports 8.1.0 at every node it names.
- [x] 1.2 Run `npm audit --package-lock-only` and see no `css-what` finding; see the other findings unchanged or fewer.
- [x] 1.3 Run `nox -s asset_validation`, the gate's own command, and see the session pass, which proves `svgo` still validates the brand assets.

## 2. Proof

- [x] 2.1 Prove the lane head with `ethos prove --execute --full --json` and see `verdict` `pass`.
