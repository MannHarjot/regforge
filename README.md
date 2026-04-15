# RegForge — FPGA Register Map Generator & Validator

RegForge is an internal tooling application for FPGA firmware engineers. Upload SystemRDL register definition files, validate them against hardware design rules, browse the register map, and auto-generate synchronized C/C++ headers, VHDL packages, and HTML documentation from a single source of truth.

## Quick Start

```bash
pip install -r requirements.txt
python run.py
```
open https://regforge.up.railway.app/
Open http://localhost:5000 in your browser.

## Features

- **Upload & Parse** — Upload `.rdl` files; RegForge parses them with `systemrdl-compiler` and stores the full register map in SQLite.
- **Validation** — Runs 8+ rules automatically: overlapping fields, address collisions, bit range violations, field width mismatches, duplicate names, gap detection, alignment warnings.
- **Register Browser** — Navigate registers with a sidebar tree; view bit maps and field tables for each register.
- **Version History** — Every upload creates a new versioned snapshot. Old versions are never deleted.
- **Version Diff** — Side-by-side diff between any two versions showing added/removed/modified registers and fields.
- **Code Generation** — One-click download for:
  - C/C++ header (`.h`) with `#define` offsets, masks, shifts, and helper macros
  - VHDL package (`.vhd`) with constants for offsets, field positions, and reset values
  - Standalone HTML documentation with a visual bit map for every register

## Project Structure

```
regforge/
├── run.py                    # Entry point
├── config.py                 # Dev / test config
├── requirements.txt
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── extensions.py         # SQLAlchemy, Flask-Migrate
│   ├── models/               # Project, Version, Register, Field
│   ├── routes/               # main, projects, upload, registers, validation, diff, generate
│   ├── services/             # parser_service, validation_service, generator_service, diff_service
│   ├── templates/            # Jinja2 HTML templates
│   │   └── codegen/          # .j2 templates for C, VHDL, HTML output
│   └── static/               # style.css, app.js
├── sample_rdl/               # sensor_module.rdl, comms_controller.rdl, power_management.rdl
└── tests/                    # pytest suite
```

## Running Tests

```bash
pytest
pytest --cov=app tests/       # with coverage
```

## Upgrade to PostgreSQL

Change one line in `config.py`:

```python
SQLALCHEMY_DATABASE_URI = 'postgresql://user:pass@localhost:5432/regforge'
```

Add `psycopg2-binary` to `requirements.txt`. Everything else stays identical.

## Sample RDL Files

Three sample `.rdl` files are included in `sample_rdl/`:

| File | Description |
|------|-------------|
| `sensor_module.rdl` | Camera sensor control (4 registers) |
| `comms_controller.rdl` | UART-style serial controller (6 registers) |
| `power_management.rdl` | Power rail control and fault detection (6 registers) |

## Validation Rules

| Rule | Severity | Description |
|------|----------|-------------|
| `overlapping_fields` | Error | Two fields claim the same bit positions |
| `address_collision` | Error | Two registers at the same offset |
| `invalid_bit_range` | Error | Field bit_high exceeds register width |
| `field_width_mismatch` | Error | Field width ≠ bit_high − bit_low + 1 |
| `duplicate_field_name` | Error | Two fields with the same name in one register |
| `zero_width_field` | Error | Field with width ≤ 0 |
| `missing_reset_value` | Warning | Non-reserved field has no reset value |
| `gap_detection` | Warning | Bits not covered by any field (should be reserved) |
| `address_alignment` | Warning | Register offset not aligned to its width |
