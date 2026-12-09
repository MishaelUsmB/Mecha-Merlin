# eurobot_arena

## Purpose

Owns reusable Eurobot 2027 arena assets, geometry configuration, and
field-object placement data.

## Directory structure

- `assets/`: original field artwork and other reusable assets.
- `config/`: arena dimensions and object configuration.
- `models/`: reusable arena-object models, to be added when validated.

## Conventions

- Use metres for physical dimensions.
- Use radians for angles.
- Keep object placement data separate from model geometry.
- Keep visual artwork separate from collision geometry.
- Document the arena coordinate frame before adding object positions.

## Current status

- Official SVG copied to `assets/table.svg`.
- Arena dimensions recorded from the SVG.
- Border geometry, coordinate convention, ArUco dictionary, and marker
  size still require verification against the official rules.

