## REMOVED Requirements

### Requirement: hook installation retires the legacy runtime locator

**Reason**: No governed repository holds `ethos-runtime-python` any more, so the removal has nothing
left to do.

**Migration**: A repository that still holds it installs 0.2.0 first, which removes it, or deletes
the file; no current runtime reads it.
