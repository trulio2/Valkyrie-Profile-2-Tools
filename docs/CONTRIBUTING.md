# Contributing

Contributions to the tools, tests, documentation and language packs are
welcome.

By submitting one you agree to license it under `GPL-3.0-only`, the same as
the project, and confirm you have the right to do so. Copyright stays with
each contributor.

## Before opening a pull request

```bash
python -m unittest discover -s tests -q
python vp2_translate.py check-pack <locale>
```

## What must not be committed

- disc images, executables, save states, or anything extracted from them;
- the game's **script** — dialogue, menu labels, system messages: the text a
  language pack refers to by identity rather than quoting;
- fonts, glyph bitmaps, graphics, audio or caches taken from a release;
- anything generated into `workspace/`, `build/` or `dist/`.

A language pack's `translated` column is the only script you may add.

## Language packs

A pack row is a record identity and your text. Keep the identity columns as
generated; `check-pack` verifies them.

Some lines are shown in several parts, separated by `<PART>` in the
reference. Keep the same number of parts in your text, and don't add
`<PART>` anywhere else; for a pause, use `...`.

Adding a language: copy `translations/_template` to a folder named for your
locale and set `locale` and `name` in its `pack.toml`. The template has every
table and row a pack needs, with nothing written in it. Two files are yours to
fill: `shared-font-slots.csv`, with the characters your language needs in the
menus, and `build-profile.csv`, with a row for each resource you start
translating (copy the row from an existing pack) — a build writes what that
file names and nothing else. Format details are in
[translation-format.md](translation-format.md).

A translation may be your own expression while still being based on a
third-party work — you license only the rights you hold, and no license here
grants rights to the game itself. A translation imported from elsewhere
needs the agreement of everyone whose work it retains.

## Glyphs

Adding a character no release drew is a supported contribution and needs no
font editor: [authoring-glyphs.md](authoring-glyphs.md).
