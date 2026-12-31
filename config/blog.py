#!/usr/bin/env python3
"""
Blog posts for the portfolio: Markdown files in ``content/posts/``.

Each post is one file with a ``---`` front-matter block and a Markdown
body::

    ---
    title: Interesting Links
    slug: interesting-links
    date: 2026-10-28
    summary: A running list of links and bookmarks worth sharing.
    tags: [bookmarks]
    pinned: true
    ---

    Body in Markdown.

``title``, ``slug``, ``date`` and ``summary`` are required; ``tags``,
``pinned``, ``card`` and ``image`` are optional. ``image`` is a
site-absolute path under ``/static/`` (for example
``/static/images/project-thumbs/example.png``); when set it renders as
the board card thumbnail and post hero and replaces the generic
og:image for that post. The file must exist, so a typo breaks the
build instead of shipping a broken image. ``date`` is ``YYYY-MM-DD``. ``pinned`` posts
sort first in the list regardless of date. Unknown front-matter keys,
duplicate slugs, bad dates and empty bodies fail loudly (``ValueError``)
so a bad post breaks the build instead of publishing half-rendered.
``content/drafts/`` is never read, so unfinished posts cannot publish
by accident.

Posts are the author's own files in this repo, so bodies render with
raw HTML allowed (the ``extra`` extension) and no sanitizer: do not
feed untrusted Markdown through this loader.

Links to other sites open in a new tab (``target="_blank"`` with
``rel="noopener noreferrer"``): a post link takes the reader away from
the portfolio with no path back, so it should not replace the page.
Same-site links and ``mailto:`` links are untouched.

A ```` ```mermaid ```` fence becomes a ``.blog-mermaid`` placeholder
holding the escaped source in a ``<pre>``; ``static/js/blog-mermaid.js``
lazy-loads the vendored Mermaid library (the same one the repo modal
uses) and swaps in the rendered SVG, themed to the current light/dark
mode. Until it renders — or if loading/rendering fails — the source
shows as a code block.
"""

import re
from dataclasses import dataclass, field
from datetime import date
from html import escape as _escape_html
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import markdown

from config.site import SITE_URL

BASE_DIR = Path(__file__).resolve().parent.parent
POSTS_DIR = BASE_DIR / 'content' / 'posts'

FRONT_MATTER_KEYS = {'title', 'slug', 'date', 'summary', 'tags', 'pinned', 'card', 'image'}
REQUIRED_KEYS = {'title', 'slug', 'date', 'summary'}

_SLUG_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
_DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


@dataclass
class Post:
    """A single parsed blog post.

    Only ``html`` is rendered (templates use ``post.html``); the raw
    Markdown body is validated and then dropped, not kept on the object.
    """

    slug: str
    title: str
    date: date
    summary: str
    tags: list[str] = field(default_factory=list)
    pinned: bool = False
    card: str = ''
    image: str = ''
    html: str = ''

    @property
    def date_label(self) -> str:
        """Human date, e.g. ``October 28, 2026`` (platform-safe)."""
        return f'{self.date.strftime("%B")} {self.date.day}, {self.date.year}'

    @property
    def url_path(self) -> str:
        return f'/blog/{self.slug}/'


def slugify(title: str) -> str:
    """Turn a post title into a URL slug: lowercase, hyphens, no extras."""
    slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    return slug or 'post'


def build_post_source(title: str, post_date: date, slug: str) -> str:
    """Front-matter scaffold for a new post (body left for the author)."""
    return (
        '---\n'
        f'title: {title}\n'
        f'slug: {slug}\n'
        f'date: {post_date.isoformat()}\n'
        'summary: \n'
        'tags: []\n'
        'pinned: false\n'
        '---\n'
        '\n'
        '<!-- Write the post in Markdown below. Delete this comment. -->\n'
    )


def _parse_front_matter(text: str, path: Path) -> tuple[dict[str, str], str]:
    if not text.startswith('---\n'):
        raise ValueError(f'{path}: post must start with a --- front-matter block')
    end = text.find('\n---', 4)
    if end == -1:
        raise ValueError(f'{path}: front-matter block is not closed with ---')
    raw = text[4:end]
    body = text[end + 4 :]
    if body.startswith('\n'):
        body = body[1:]
    fields: dict[str, str] = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if ':' not in line:
            raise ValueError(f'{path}: bad front-matter line: {line!r}')
        key, value = line.split(':', 1)
        value = value.strip()
        # YAML-style quoting: a value wrapped in matching single or
        # double quotes is stored without them. The parser used to keep
        # the quotes, so a quoted title rendered with literal "..." in
        # the h1, the blog card, and the RSS feed (caught 2026-11-28:
        # the Dead as Disco post shipped that way).
        if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
            value = value[1:-1]
        fields[key.strip()] = value
    unknown = set(fields) - FRONT_MATTER_KEYS
    if unknown:
        raise ValueError(f'{path}: unknown front-matter keys: {sorted(unknown)}')
    missing = REQUIRED_KEYS - set(fields)
    if missing:
        raise ValueError(f'{path}: missing front-matter keys: {sorted(missing)}')
    return fields, body


def _parse_tags(value: str, path: Path) -> list[str]:
    value = value.strip()
    if value.startswith('[') and value.endswith(']'):
        value = value[1:-1]
    tags = [tag.strip().strip('\'"') for tag in value.split(',') if tag.strip()]
    if any(not tag for tag in tags):
        raise ValueError(f'{path}: empty tag in tags list')
    return tags


def _parse_bool(value: str, path: Path) -> bool:
    lowered = value.strip().lower()
    if lowered in {'true', 'yes', '1'}:
        return True
    if lowered in {'false', 'no', '0'}:
        return False
    raise ValueError(f'{path}: pinned must be true or false, got {value!r}')


_SITE_NETLOC = urlparse(SITE_URL).netloc.lower()


def _is_external_link(href: str) -> bool:
    """True when ``href`` leaves this site (different host).

    Relative links, same-site absolute links, fragments, ``mailto:``
    and friends have no foreign host and stay in the same tab.
    Protocol-relative links (``//host/...``) carry a host too.
    """
    parsed = urlparse(href)
    if not parsed.netloc:
        return False
    if parsed.scheme not in ('', 'http', 'https'):
        return False
    return parsed.netloc.lower() != _SITE_NETLOC


class _ExternalLinkRewriter(HTMLParser):
    """Re-emit HTML, marking external ``<a>`` tags to open in a new tab.

    A parser, not a regex: Markdown bodies allow raw HTML, so only a
    real parse can tell a link apart from a code sample that mentions
    one. Everything except the added attributes round-trips verbatim.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.parts: list[str] = []

    @staticmethod
    def _attrs(attrs: list[tuple[str, str | None]]) -> str:
        out = []
        for name, value in attrs:
            if value is None:
                out.append(f' {name}')
            else:
                out.append(f' {name}="{_escape_html(value, quote=True)}"')
        return ''.join(out)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs = list(attrs)
        if tag == 'a':
            href = next((v for k, v in attrs if k == 'href'), None)
            names = {k for k, _ in attrs}
            if href is not None and _is_external_link(href):
                if 'target' not in names:
                    attrs.append(('target', '_blank'))
                if 'rel' not in names:
                    attrs.append(('rel', 'noopener noreferrer'))
        self.parts.append(f'<{tag}{self._attrs(attrs)}>')

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.parts.append(f'<{tag}{self._attrs(attrs)} />')

    def handle_endtag(self, tag: str) -> None:
        self.parts.append(f'</{tag}>')

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def handle_entityref(self, name: str) -> None:
        self.parts.append(f'&{name};')

    def handle_charref(self, name: str) -> None:
        self.parts.append(f'&#{name};')

    def handle_comment(self, data: str) -> None:
        self.parts.append(f'<!--{data}-->')

    def handle_decl(self, decl: str) -> None:
        self.parts.append(f'<!{decl}>')

    def handle_pi(self, data: str) -> None:
        self.parts.append(f'<?{data}>')


def _open_external_links_in_new_tab(html: str) -> str:
    rewriter = _ExternalLinkRewriter()
    rewriter.feed(html)
    rewriter.close()
    return ''.join(rewriter.parts)


_MERMAID_BLOCK_RE = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL)


def _mermaid_placeholders(html: str) -> str:
    """Turn mermaid code fences into diagram placeholders.

    The source stays escaped inside a ``<pre>`` (it is already escaped
    by the Markdown renderer), so the no-JS / render-failure fallback
    is the source as a code block, same as the repo modal.
    """
    return _MERMAID_BLOCK_RE.sub(r'<div class="blog-mermaid"><pre>\1</pre></div>', html)


_IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}


def _validate_image(value: str, path: Path) -> str:
    """Validate an ``image:`` front-matter path, returning it unchanged.

    Site-absolute under ``/static/`` only, raster extensions only (the
    same file doubles as og:image, where SVG does not render), and the
    file must exist on disk.
    """
    if not value:
        return ''
    if not value.startswith('/static/') or '..' in value.split('/'):
        raise ValueError(f'{path}: image must be a /static/ path, got {value!r}')
    if Path(value).suffix.lower() not in _IMAGE_EXTENSIONS:
        raise ValueError(f'{path}: image must be png, jpg, gif or webp, got {value!r}')
    if not (BASE_DIR / value.lstrip('/')).is_file():
        raise ValueError(f'{path}: image file does not exist: {value!r}')
    return value


def parse_post(path: Path) -> Post:
    """Parse one post file, validating its front matter and body."""
    text = path.read_text(encoding='utf-8')
    fields, body = _parse_front_matter(text, path)
    slug = fields['slug']
    if not _SLUG_RE.match(slug):
        raise ValueError(f'{path}: slug must be lowercase letters, digits and hyphens: {slug!r}')
    if not _DATE_RE.match(fields['date']):
        raise ValueError(f'{path}: date must be YYYY-MM-DD, got {fields["date"]!r}')
    try:
        parsed_date = date.fromisoformat(fields['date'])
    except ValueError as exc:
        raise ValueError(f'{path}: invalid date {fields["date"]!r}') from exc
    if not body.strip():
        raise ValueError(f'{path}: post body is empty')
    html = markdown.markdown(body, extensions=['extra', 'sane_lists'], output_format='html5')
    html = _mermaid_placeholders(html)
    html = _open_external_links_in_new_tab(html)
    return Post(
        slug=slug,
        title=fields['title'],
        date=parsed_date,
        summary=fields['summary'],
        tags=_parse_tags(fields.get('tags', ''), path),
        pinned=_parse_bool(fields.get('pinned', 'false'), path),
        card=fields.get('card', ''),
        image=_validate_image(fields.get('image', ''), path),
        html=html,
    )


def all_tags(posts: list[Post] | None = None) -> list[str]:
    """Every distinct tag across ``posts`` (or all posts), sorted.

    Tags are the front-matter tokens as written — lowercase, hyphenated,
    URL-safe in practice — so a tag doubles as its own URL segment.
    """
    source = posts if posts is not None else load_posts()
    return sorted({tag for post in source for tag in post.tags})


def posts_for_tag(tag: str, posts: list[Post] | None = None) -> list[Post]:
    """Posts carrying ``tag``, in the same pinned-then-newest order."""
    source = posts if posts is not None else load_posts()
    return [post for post in source if tag in post.tags]


def tag_counts(posts: list[Post] | None = None) -> list[tuple[str, int]]:
    """(tag, post count) pairs across ``posts`` (or all posts).

    Sorted by count descending, then tag name, so the most-used tag
    leads the Blog tab filter row. Counts are derived from the loaded
    posts, never hardcoded: a new tag gets a pill automatically, and a
    tag with no posts gets none.
    """
    source = posts if posts is not None else load_posts()
    counts: dict[str, int] = {}
    for post in source:
        for tag in post.tags:
            counts[tag] = counts.get(tag, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def tag_url_path(tag: str) -> str:
    return f'/blog/tag/{tag}/'


def related_posts(post: Post, posts: list[Post] | None = None, limit: int = 7) -> list[Post]:
    """Posts sharing at least one tag with ``post``, excluding itself.

    Ranked by shared-tag count (most shared first), then by the usual
    pinned-then-newest order, so a post sharing two tags outranks one
    sharing one. A post with no tags — or no tag in common with any
    other post — has no related posts, and the section stays hidden.

    Limit is 7: it was raised from 3 to 4 when Securing Discord was
    cut out of a sibling's Related list while that sibling still
    listed it, from 4 to 6 when the exif-scrub post (sharing
    javascript and privacy with six others) broke the same
    reciprocity the orphan test asserts, and from 6 to 7 when the
    cover-disc-catalog post (sharing react and typescript with
    exif-scrub) pushed the GoatCounter post out of exif-scrub's
    list the same way.
    """
    source = posts if posts is not None else load_posts()
    own_tags = set(post.tags)
    if not own_tags:
        return []
    scored = [
        (len(own_tags & set(other.tags)), index, other)
        for index, other in enumerate(source)
        if other.slug != post.slug and own_tags & set(other.tags)
    ]
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [other for _, _, other in scored[:limit]]


def posts_without_related(posts: list[Post] | None = None) -> list[Post]:
    """Posts with no Related posts section — nothing shares a tag.

    A new post lands here when its tags are all new (or it has none),
    so a test can require each one to be deliberately allowlisted
    rather than silently shipping with an empty Related section.
    """
    source = posts if posts is not None else load_posts()
    return [post for post in source if not related_posts(post, source)]


def load_posts(posts_dir: Path | None = None) -> list[Post]:
    """Load every post in ``posts_dir``, pinned first, then newest first.

    An empty or missing directory is a valid empty blog: the Blog tab
    only renders when this returns posts.
    """
    directory = Path(posts_dir) if posts_dir is not None else POSTS_DIR
    if not directory.is_dir():
        return []
    posts = [parse_post(path) for path in sorted(directory.glob('*.md'))]
    seen: set[str] = set()
    for post in posts:
        if post.slug in seen:
            raise ValueError(f'duplicate blog slug: {post.slug!r}')
        seen.add(post.slug)
    posts.sort(key=lambda p: (not p.pinned, -p.date.toordinal(), p.slug))
    return posts
