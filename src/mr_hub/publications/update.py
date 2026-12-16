"""Merging works found on OpenAlex into the stored publications.

The stored file wins: existing entries are never changed or removed, because they may have been corrected by hand
(titles, author spelling, ResearchGate links, research areas). New DOIs are appended and reported, so a person can
assign their research areas.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from mr_hub.data.models import Publication


@dataclass
class UpdateReport:
    """What an update found.

    Attributes:
        added: New publications appended to the store.
        not_in_source: Stored publications that the source did not return (kept; listed for information).
    """

    added: list[Publication] = field(default_factory=list)
    not_in_source: list[Publication] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        """True when the store gained publications."""
        return bool(self.added)

    def to_markdown(self) -> str:
        """Summary for the console and the body of the automatic pull request."""
        lines = [f"**New publications:** {len(self.added)}", ""]
        for publication in self.added:
            lines.append(f"- {publication.year} · [{publication.title}]({publication.doi_url}) ({publication.kind})")
        if self.added:
            lines += [
                "",
                "New entries have no research area yet: add the area keys (see `content/group.yaml`) under `areas:` "
                "in `content/publications.yaml`, check the authors and title, then run "
                "`uv run python main.py render`.",
            ]
        if self.not_in_source:
            lines += ["", f"**Kept, but not found on OpenAlex:** {len(self.not_in_source)}", ""]
            lines += [f"- [{p.title}]({p.doi_url})" for p in self.not_in_source]
        return "\n".join(lines) + "\n"


def merge(existing: list[Publication], found: list[Publication]) -> tuple[list[Publication], UpdateReport]:
    """Append the publications in ``found`` whose DOI is not stored yet.

    Args:
        existing: Stored publications, in file order.
        found: Publications from the source.

    Returns:
        The merged list (existing order kept, new entries appended newest first) and a report.
    """
    stored = {publication.key for publication in existing}
    found_keys = {publication.key for publication in found}
    report = UpdateReport()
    for publication in sorted(found, key=lambda p: -p.year):
        if publication.key not in stored:
            stored.add(publication.key)
            report.added.append(publication)
    report.not_in_source = [publication for publication in existing if publication.key not in found_keys]
    return [*existing, *report.added], report
