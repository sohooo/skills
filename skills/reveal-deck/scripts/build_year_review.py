#!/usr/bin/env python3
"""Build a dense year-review slide fragment from dated titles and subtitles."""
import argparse
import calendar
from datetime import date
from html import escape
import json
from pathlib import Path


def build(data, mode='monthly'):
    year = data['year']
    if not isinstance(year, int) or not 1000 <= year <= 9999:
        raise ValueError('year must be a four-digit integer')
    groups = {month: [] for month in range(1, 13)}
    for event in data['events']:
        when = date.fromisoformat(event['date'])
        if when.year != year:
            raise ValueError('Every event must belong to the chosen year')
        # Bound this dense composition; use a detail slide for longer material.
        for field, limit in [('title', 22), ('subtitle', 28)]:
            if not isinstance(event[field], str) or not event[field].strip() or len(event[field]) > limit:
                raise ValueError(f'{field} must contain 1–{limit} characters')
        groups[when.month].append((when, event))
    if any(len(items) > 3 for items in groups.values()):
        raise ValueError('Atlas supports up to three events per month; split dense months into a detail slide')
    title = data.get('title', 'A year of forward motion')
    if not isinstance(title, str) or len(title) > 48:
        raise ValueError('title must be text of at most 48 characters')
    slides = []
    start, end = date(year, 1, 1), date(year, 12, 31)
    for step in (range(1, 13) if mode == 'monthly' else [None]):
        label = calendar.month_name[step] if step else 'Full year'
        attrs = f' data-year-through="{step}"' if step else ''
        panels = []
        for month, items in groups.items():
            entries = ''.join(f'<article class="atlas-entry" data-event-date="{when.isoformat()}"><time datetime="{when.isoformat()}" aria-label="{when.isoformat()}">{when.day:02}</time><h3>{escape(event["title"])}</h3><p>{escape(event["subtitle"])}</p></article>' for when, event in sorted(items, key=lambda pair: pair[0]))
            active = ' is-current' if month == step else ''
            panels.append(f'<div class="atlas-month{active}"><div class="atlas-month-label"><span>{calendar.month_abbr[month].upper()}</span><span>{month:02}</span></div>{entries}</div>')
        ticks = ''.join(f'<span style="left:{(date(year,m,1)-start).days/(end-start).days*100:.4f}%">{calendar.month_abbr[m]}</span>' for m in range(1,13))
        last = date(year, step, calendar.monthrange(year, step)[1]) if step else end
        slides.append(f'''<section data-transition="none" aria-label="{year} review — {label}">
  <p class="positioned eyebrow muted" style="left:80px;top:55px">{year} / {escape(data.get('eyebrow', 'Year in review'))} / {label}</p>
  <h2 class="positioned" style="left:80px;top:105px;font-size:48px">{escape(title)}</h2>
  <div data-year-timeline="{year}"{attrs} data-year-duration="{1600 if step else 18000}">
    <div class="year-atlas">{''.join(panels)}</div>
    <div class="year-rail atlas-rail" aria-label="Calendar progress for {year}">
      <div class="year-labels"><span>1.1.{year}</span><span class="year-current" aria-hidden="true">{last.day}.{last.month}.</span><span>31.12.{year}</span></div>
      <div class="year-bar" aria-hidden="true"><div class="year-bar-fill"></div></div>
      <div class="atlas-month-ticks" aria-hidden="true">{ticks}</div>
    </div>
  </div>
  <aside class="notes">{escape(data.get('note', ''))} Advance to step to the next month; go back to replay the previous month. Dates within each month determine reveal timing. Earlier events remain visible. December completes the year.</aside>
</section>''')
    return '\n'.join(slides) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--mode', choices=['monthly', 'continuous'], default='monthly')
    args = parser.parse_args()
    try:
        result = build(json.loads(args.input.read_text()), args.mode)
        with args.output.open('x') as output:
            output.write(result)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
