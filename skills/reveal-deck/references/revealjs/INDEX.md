# Offline reveal.js developer documentation

Complete English Markdown page set from the [official documentation repository](https://github.com/reveal/revealjs.com/tree/66a163e0681414480993917e62e1ec9273519e21), pinned to `66a163e0681414480993917e62e1ec9273519e21`. Includes 41 upstream pages, the full demonstration source, and repository images. This is documentation to read, not a runnable mirror of the website.

## Start here

- [Markup](pages/markup.md), [layout](pages/layout.md), [configuration](pages/config.md)
- [Auto-Animate](pages/auto-animate.md), [fragments](pages/fragments.md), [transitions](pages/transitions.md)
- [API](pages/api.md), [events](pages/events.md), [initialization](pages/initialization.md)
- [Plugins](pages/plugins.md), [plugin development](pages/creating-plugins.md)
- [Speaker view](pages/speaker-view.md), [PDF export](pages/pdf-export.md)

Read only the pages relevant to the current task. Search locally, for example:

```sh
rg -n 'data-auto-animate|autoAnimateDuration' pages/
rg -n 'pdfSeparateFragments|showNotes' pages/
```

## Version and offline boundaries

The bundled runtime is **reveal.js 6.0.2**. The documentation site tracks development independently; this commit is an exact documentation snapshot, not a release-tagged 6.0.2 manual. Verify version badges, option behavior and plugin availability against the vendored runtime when needed.

The skill ships core and speaker notes only. Documentation for other plugins, React, math, multiplex, npm installation and remote media describes upstream capabilities, not additional installed dependencies. Follow the skill's offline constraints when using those examples; never copy a remote dependency into a deck without vendoring it first.

All English Markdown pages in the source archive are included, including the home and course landing pages for completeness. Translations, the commercial video course, linked third-party manuals/wiki/release history, remote images/videos, and executable website demos are outside this snapshot. No network access is needed to read the prose or code. Some embedded illustrations remain online references; the live demos are available as source markup.

## Provenance and maintenance

- `upstream/` preserves the original page bytes, navigation, package license declaration, agent index and demo source.
- `pages/` removes site frontmatter and Nunjucks raw delimiters and rewrites documentation links and local image paths outside code fences. Prose, tables and examples are retained; upstream HTML examples remain source HTML inside Markdown.
- Code fences are unchanged. Internal documentation hyperlinks resolve to local pages. Live demo query URLs and third-party URLs remain online references. Website-specific heading attributes and fragments are retained; anchor rendering may vary between Markdown viewers.
- `images/` contains all images shipped in the documentation repository, unchanged.
- `manifest.json` records the commit, archive SHA-256, source inventory and per-file checksums.
- [License and attribution](LICENSE.txt); upstream declares MIT in [package.json](upstream/package.json).

Verify this snapshot without network access:

```sh
python3 ../../scripts/vendor_docs.py --check .
```

To update, download an official source archive pinned to a full commit SHA, then import into a new directory and review the diff. Never fetch documentation during ordinary authoring:

```sh
python3 /path/to/reveal-deck/scripts/vendor_docs.py \
  --archive /path/to/revealjs.com-COMMIT.tar.gz \
  --revision COMMIT --runtime-version 6.0.2 --output /tmp/revealjs-docs-next
```

## All pages

- [API Methods](pages/api.md)
- [Auto-Animate](pages/auto-animate.md)
- [Auto-Slide](pages/auto-slide.md)
- [Backgrounds](pages/backgrounds.md)
- [Presenting Code](pages/code.md)
- [Config](pages/config.md)
- [Mastering reveal.js](pages/course.md)
- [Creating Plugins](pages/creating-plugins.md)
- [Events](pages/events.md)
- [Fragments](pages/fragments.md)
- [Fullscreen](pages/fullscreen.md)
- [The HTML presentation framework](pages/index.md)
- [Initialization](pages/initialization.md)
- [Installation](pages/installation.md)
- [Jump to Slide](pages/jump-to-slide.md)
- [Keyboard](pages/keyboard.md)
- [Layout](pages/layout.md)
- [Lightbox](pages/lightbox.md)
- [Links](pages/links.md)
- [Markdown](pages/markdown.md)
- [Markup](pages/markup.md)
- [Math](pages/math.md)
- [Media](pages/media.md)
- [Multiplex](pages/multiplex.md)
- [Overview](pages/overview.md)
- [PDF Export](pages/pdf-export.md)
- [Plugins](pages/plugins.md)
- [postMessage](pages/postmessage.md)
- [Presentation Size](pages/presentation-size.md)
- [Presentation State](pages/presentation-state.md)
- [React (Manual Setup)](pages/react-legacy.md)
- [React](pages/react.md)
- [Scroll View](pages/scroll-view.md)
- [Slide Numbers](pages/slide-numbers.md)
- [Slide Visibility](pages/slide-visibility.md)
- [Speaker View](pages/speaker-view.md)
- [Themes](pages/themes.md)
- [Touch Navigation](pages/touch-navigation.md)
- [Transitions](pages/transitions.md)
- [Upgrade Instructions](pages/upgrading.md)
- [Vertical Slides](pages/vertical-slides.md)
- [Official demo markup](pages/demo.md)
