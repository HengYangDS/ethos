# Tasks

## 1. Declare one-segment paths only after a declared host

- [x] 1.1 Carry a one-segment declared path as a host-bound trail in the shared feed, read only
  where a declared host and its optional port are followed by `/` and that segment.
  (`peer_identity.py`: `Feed.trails`, `Feed.bound_paths`, `_spanned`)
- [x] 1.2 Prove in the scan tests that a host-bound trail replaces only its prefix, and that the
  segment alone stays. (`test_paradigm_peer_identity.py`: `test_each_occurrence_takes_one_form`)
- [x] 1.3 Prove in rebuild readiness that a typed span of a host, its port and one segment reaches
  `ready_to_rebuild` with its own count, while a `paths` entry of one segment still refuses.
  and a retain prefix that starts with a declared trail refuses
  (`test_readiness.py`: `test_a_one_segment_path_binds_only_after_its_declared_host`,
  `test_a_retain_prefix_that_starts_with_a_declared_trail_refuses`; `test_binding.py`: `segment`
  case)
