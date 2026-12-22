#!/usr/bin/env python3
"""
Profile models for the portfolio.

Only the AboutMe profile data remains: the baked-in project catalog
(ProjectData and friends) was removed with the GSA MAS Checklist,
Schedule Maker, and the /projects page. Project listings now come
from GitHub at runtime (homepage Projects tab, retro Top 8).
"""

from dataclasses import dataclass, field


@dataclass
class ToolGroup:
    """A labelled group of tool/technology tags for the Tools & Tech widget."""

    label: str
    icon: str  # Bootstrap Icons class, e.g. "bi-phone"
    tools: list[str]


@dataclass
class GlossaryEntry:
    """A one-definition glossary entry for a Tools & Tech pill."""

    definition: str
    url: str | None = None  # Official source; None when there is none.
    icon: str | None = None  # Simple Icons slug in static/vendor/simple-icons/.
    # Optional worked example on this site (a blog post path such as
    # /blog/example/). Internal links stay in the same tab; the modal
    # renders the label next to the official-site link. Both fields are
    # set together or neither is, which a test enforces.
    example_url: str | None = None
    example_label: str | None = None
    # Optional dated evidence line rendered under the definition
    # (GitHub profile stats). Static text, verified when written and
    # dated in the string itself, like the Contributions card stats.
    stats: str | None = None
    # Optional long-form detail rendered in its own scrolling region
    # inside the modal (Agile: the 12 Principles). Title, items, and
    # attribution are set together or not at all, which a test
    # enforces; the source link is external and opens in a new tab.
    detail_title: str | None = None
    detail_items: tuple[str, ...] = ()
    detail_attribution: str | None = None
    detail_url: str | None = None
    detail_url_label: str | None = None


@dataclass
class AboutMe:
    """Static profile data rendered on the homepage About Me widget."""

    name: str
    bio: str
    profile_image: str  # filename relative to static/images/
    badges: list[str] = field(default_factory=list)
    highlights: list[str] = field(default_factory=list)
    # No percentage skill bars: they were never rendered, and a self-assigned
    # 90 vs 88 proves nothing. The tool groups are the evidence instead.
    tool_groups: list[ToolGroup] = field(default_factory=list)
