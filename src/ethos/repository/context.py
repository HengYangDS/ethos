"""Derive repository context from the selected explicit adoption profile."""

import hashlib
from typing import TYPE_CHECKING

from ethos.contracts.paradigm.declaration import load_repository_paradigm
from ethos.repository.profile import INVALID_PROFILE_ERROR
from ethos.repository.profile import load_repository_profile
from ethos.repository.release.resources import GUIDANCE_RESOURCE
from ethos.repository.release.resources import canonical_resource
from ethos.repository.release.resources import packaged_resource

if TYPE_CHECKING:
    from pathlib import Path


def repository_context(root: Path) -> dict[str, object]:
    """Project repository context from its explicit profile and the declared reader roles."""
    profile = load_repository_profile(root)
    if profile.state == "invalid":
        raise ValueError(INVALID_PROFILE_ERROR)
    guidance_path = packaged_resource(GUIDANCE_RESOURCE).resolve(strict=True)
    guidance = guidance_path.read_bytes()
    sources = []
    for row in load_repository_paradigm().documents.reader:
        path = canonical_resource(row.path).resolve(strict=True)
        data = path.read_bytes()
        lines = data.decode(encoding="utf-8").splitlines()
        sources.append(
            {
                "origin": "product",
                "role": row.role,
                "source": row.path,
                "path": path.as_posix(),
                "sha256": hashlib.sha256(data).hexdigest(),
                "nonblank_lines": sum(bool(line.strip()) for line in lines),
            }
        )
    return {
        "contract": "governed_repository",
        "profile": profile.declaration.profile_id if profile.declaration else "unbound",
        "repository": str(root.resolve()),
        "reader_projection_commands": ["ethos status"],
        "truth_boundary": "repository",
        "profile_boundary": "profile_or_adapter",
        "agent_guidance": {
            "authority": "product_projection",
            "media_type": "text/markdown",
            "sha256": hashlib.sha256(guidance).hexdigest(),
            "path": guidance_path.as_posix(),
            "sources": sources,
        },
    }
