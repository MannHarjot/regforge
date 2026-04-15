from collections import defaultdict


def validate_registers(registers: list) -> dict:
    """
    Run all validation rules against parsed register data.

    Returns:
        {
            "status": "passed" | "passed_with_warnings" | "failed",
            "errors": [...],
            "warnings": [...],
            "summary": {...}
        }
    """
    errors = []
    warnings = []

    errors.extend(_check_address_collisions(registers))

    for reg in registers:
        errors.extend(_check_overlapping_fields(reg))
        errors.extend(_check_invalid_bit_range(reg))
        errors.extend(_check_field_width_mismatch(reg))
        errors.extend(_check_duplicate_field_names(reg))
        errors.extend(_check_zero_width_fields(reg))
        warnings.extend(_check_missing_reset_values(reg))
        warnings.extend(_check_gap_detection(reg))
        warnings.extend(_check_address_alignment(reg))

    if errors:
        status = 'failed'
    elif warnings:
        status = 'passed_with_warnings'
    else:
        status = 'passed'

    return {
        'status': status,
        'errors': errors,
        'warnings': warnings,
        'summary': {
            'total_registers': len(registers),
            'total_fields': sum(len(r.get('fields', [])) for r in registers),
            'error_count': len(errors),
            'warning_count': len(warnings)
        }
    }


def _check_overlapping_fields(register: dict) -> list:
    """Check if any two fields in a register claim overlapping bit ranges."""
    fields = [f for f in register.get('fields', []) if not f.get('is_reserved', False)]
    issues = []

    for i in range(len(fields)):
        for j in range(i + 1, len(fields)):
            a = fields[i]
            b = fields[j]
            a_high, a_low = a['bit_high'], a['bit_low']
            b_high, b_low = b['bit_high'], b['bit_low']

            if a_low <= b_high and b_low <= a_high:
                overlap_low = max(a_low, b_low)
                overlap_high = min(a_high, b_high)
                issues.append({
                    'rule': 'overlapping_fields',
                    'register': register['name'],
                    'message': (
                        f"Fields '{a['name']}' [{a_high}:{a_low}] and "
                        f"'{b['name']}' [{b_high}:{b_low}] overlap at bits "
                        f"[{overlap_high}:{overlap_low}]"
                    ),
                    'severity': 'error'
                })

    return issues


def _check_address_collisions(registers: list) -> list:
    """Check if any two registers share the same address offset."""
    offset_map = defaultdict(list)
    for reg in registers:
        offset_map[reg['offset']].append(reg['name'])

    issues = []
    for offset, names in offset_map.items():
        if len(names) > 1:
            issues.append({
                'rule': 'address_collision',
                'register': ', '.join(names),
                'message': (
                    f"Registers {names} all claim offset 0x{offset:04X}"
                ),
                'severity': 'error'
            })

    return issues


def _check_missing_reset_values(register: dict) -> list:
    """Flag non-reserved fields with no reset value defined."""
    issues = []
    for field in register.get('fields', []):
        if not field.get('is_reserved', False) and field.get('reset_value') is None:
            issues.append({
                'rule': 'missing_reset_value',
                'register': register['name'],
                'message': (
                    f"Field '{field['name']}' in register '{register['name']}' "
                    f"has no reset value defined — power-on behavior is undefined"
                ),
                'severity': 'warning'
            })
    return issues


def _check_invalid_bit_range(register: dict) -> list:
    """Check if any field's bit_high exceeds (register_width - 1)."""
    max_bit = register.get('width', 32) - 1
    issues = []
    for field in register.get('fields', []):
        if field['bit_high'] > max_bit:
            issues.append({
                'rule': 'invalid_bit_range',
                'register': register['name'],
                'message': (
                    f"Field '{field['name']}' bit_high={field['bit_high']} exceeds "
                    f"register width {register.get('width', 32)} (max bit: {max_bit})"
                ),
                'severity': 'error'
            })
        if field['bit_low'] < 0:
            issues.append({
                'rule': 'invalid_bit_range',
                'register': register['name'],
                'message': (
                    f"Field '{field['name']}' has negative bit_low={field['bit_low']}"
                ),
                'severity': 'error'
            })
    return issues


def _check_gap_detection(register: dict) -> list:
    """Find bits within the register width not covered by any field."""
    width = register.get('width', 32)
    covered = set()

    for field in register.get('fields', []):
        for bit in range(field['bit_low'], field['bit_high'] + 1):
            covered.add(bit)

    all_bits = set(range(width))
    gaps = sorted(all_bits - covered)

    if not gaps:
        return []

    # Group consecutive gaps into ranges
    ranges = []
    start = gaps[0]
    end = gaps[0]
    for bit in gaps[1:]:
        if bit == end + 1:
            end = bit
        else:
            ranges.append((start, end))
            start = bit
            end = bit
    ranges.append((start, end))

    issues = []
    for low, high in ranges:
        issues.append({
            'rule': 'gap_detection',
            'register': register['name'],
            'message': (
                f"Register '{register['name']}' has undefined bits [{high}:{low}] "
                f"— consider marking as reserved"
            ),
            'severity': 'warning'
        })

    return issues


def _check_field_width_mismatch(register: dict) -> list:
    """Verify that field.width == (field.bit_high - field.bit_low + 1)."""
    issues = []
    for field in register.get('fields', []):
        expected_width = field['bit_high'] - field['bit_low'] + 1
        if field['width'] != expected_width:
            issues.append({
                'rule': 'field_width_mismatch',
                'register': register['name'],
                'message': (
                    f"Field '{field['name']}' width={field['width']} does not match "
                    f"bit range [{field['bit_high']}:{field['bit_low']}] "
                    f"(expected width={expected_width})"
                ),
                'severity': 'error'
            })
    return issues


def _check_duplicate_field_names(register: dict) -> list:
    """Check for two fields with the same name in one register."""
    names = [f['name'] for f in register.get('fields', [])]
    seen = set()
    duplicates = set()
    for name in names:
        if name in seen:
            duplicates.add(name)
        seen.add(name)

    issues = []
    for name in duplicates:
        issues.append({
            'rule': 'duplicate_field_name',
            'register': register['name'],
            'message': (
                f"Register '{register['name']}' has duplicate field name '{name}'"
            ),
            'severity': 'error'
        })
    return issues


def _check_zero_width_fields(register: dict) -> list:
    """Flag any field with width <= 0."""
    issues = []
    for field in register.get('fields', []):
        if field['width'] <= 0:
            issues.append({
                'rule': 'zero_width_field',
                'register': register['name'],
                'message': (
                    f"Field '{field['name']}' in register '{register['name']}' "
                    f"has invalid width={field['width']}"
                ),
                'severity': 'error'
            })
    return issues


def _check_address_alignment(register: dict) -> list:
    """Warn if a register's byte offset is not aligned to its width."""
    width_bits = register.get('width', 32)
    width_bytes = width_bits // 8
    if width_bytes == 0:
        return []

    offset = register.get('offset', 0)
    if offset % width_bytes != 0:
        issues = [{
            'rule': 'address_alignment',
            'register': register['name'],
            'message': (
                f"Register '{register['name']}' at offset 0x{offset:04X} is not "
                f"aligned to its width ({width_bits}-bit = {width_bytes} bytes)"
            ),
            'severity': 'warning'
        }]
        return issues

    return []
