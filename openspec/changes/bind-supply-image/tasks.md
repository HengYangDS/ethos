## 1. The binding

- [x] 1.1 Bind the rebuilt image's digest and source commit in `.config/ci/pipeline.cue`; done when `gitlabImage` names `sha256:9ff2165b…` and `gitlabImageSource` names `4cdf46e1d`.
- [x] 1.2 Re-render `.gitlab-ci.yml` with the repository's own command; done when the `ci_templates` check passes on the bound tree.
