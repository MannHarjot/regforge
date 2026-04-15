import pytest
from app.services.parser_service import parse_rdl
from app.services.validation_service import validate_registers


def test_clean_file_passes(sample_sensor_rdl):
    """A well-formed RDL file should pass validation (no errors)."""
    parsed = parse_rdl(sample_sensor_rdl)
    result = validate_registers(parsed['registers'])
    assert result['status'] in ('passed', 'passed_with_warnings')
    assert result['summary']['error_count'] == 0


def test_overlapping_fields_detected():
    """Two fields claiming overlapping bit ranges should produce an error."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 16, 'access': 'rw',
        'fields': [
            {'name': 'field_a', 'bit_high': 7, 'bit_low': 0, 'width': 8,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False},
            {'name': 'field_b', 'bit_high': 4, 'bit_low': 0, 'width': 5,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False}
        ]
    }]
    result = validate_registers(registers)
    assert result['status'] == 'failed'
    assert any(e['rule'] == 'overlapping_fields' for e in result['errors'])


def test_address_collision_detected():
    """Two registers at the same offset should produce an error."""
    registers = [
        {'name': 'REG_A', 'offset': 0, 'width': 16, 'access': 'rw', 'fields': []},
        {'name': 'REG_B', 'offset': 0, 'width': 16, 'access': 'rw', 'fields': []}
    ]
    result = validate_registers(registers)
    assert result['status'] == 'failed'
    assert any(e['rule'] == 'address_collision' for e in result['errors'])


def test_missing_reset_value_warning():
    """Non-reserved field without reset value should produce a warning."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 16, 'access': 'rw',
        'fields': [
            {'name': 'field_a', 'bit_high': 7, 'bit_low': 0, 'width': 8,
             'reset_value': None, 'access': 'rw', 'is_reserved': False}
        ]
    }]
    result = validate_registers(registers)
    assert any(w['rule'] == 'missing_reset_value' for w in result['warnings'])


def test_reserved_fields_ignored_for_reset_warning():
    """Reserved fields without reset values should NOT produce a warning."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 16, 'access': 'rw',
        'fields': [
            {'name': 'reserved', 'bit_high': 15, 'bit_low': 0, 'width': 16,
             'reset_value': None, 'access': 'rw', 'is_reserved': True}
        ]
    }]
    result = validate_registers(registers)
    assert not any(w['rule'] == 'missing_reset_value' for w in result['warnings'])


def test_invalid_bit_range_detected():
    """Field exceeding register width should produce an error."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 16, 'access': 'rw',
        'fields': [
            {'name': 'field_a', 'bit_high': 17, 'bit_low': 0, 'width': 18,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False}
        ]
    }]
    result = validate_registers(registers)
    assert result['status'] == 'failed'
    assert any(e['rule'] == 'invalid_bit_range' for e in result['errors'])


def test_gap_detection_warning():
    """Undefined bits in a register should produce a gap warning."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 16, 'access': 'rw',
        'fields': [
            {'name': 'field_a', 'bit_high': 3, 'bit_low': 0, 'width': 4,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False}
            # bits 4-15 undefined
        ]
    }]
    result = validate_registers(registers)
    assert any(w['rule'] == 'gap_detection' for w in result['warnings'])


def test_field_width_mismatch_detected():
    """Field with width not matching bit range should produce an error."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 16, 'access': 'rw',
        'fields': [
            {'name': 'field_a', 'bit_high': 7, 'bit_low': 0, 'width': 5,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False}
        ]
    }]
    result = validate_registers(registers)
    assert result['status'] == 'failed'
    assert any(e['rule'] == 'field_width_mismatch' for e in result['errors'])


def test_duplicate_field_names_detected():
    """Two fields with the same name in a register should produce an error."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 32, 'access': 'rw',
        'fields': [
            {'name': 'ctrl', 'bit_high': 7, 'bit_low': 0, 'width': 8,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False},
            {'name': 'ctrl', 'bit_high': 15, 'bit_low': 8, 'width': 8,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False},
        ]
    }]
    result = validate_registers(registers)
    assert result['status'] == 'failed'
    assert any(e['rule'] == 'duplicate_field_name' for e in result['errors'])


def test_zero_width_field_detected():
    """Field with width 0 should produce an error."""
    registers = [{
        'name': 'TEST_REG', 'offset': 0, 'width': 16, 'access': 'rw',
        'fields': [
            {'name': 'field_a', 'bit_high': 0, 'bit_low': 0, 'width': 0,
             'reset_value': 0, 'access': 'rw', 'is_reserved': False}
        ]
    }]
    result = validate_registers(registers)
    assert result['status'] == 'failed'
    assert any(e['rule'] == 'zero_width_field' for e in result['errors'])


def test_address_alignment_warning():
    """Misaligned register should produce an alignment warning."""
    registers = [{
        'name': 'TEST_REG', 'offset': 3, 'width': 32, 'access': 'rw',
        'fields': []
    }]
    result = validate_registers(registers)
    assert any(w['rule'] == 'address_alignment' for w in result['warnings'])


def test_aligned_register_no_warning():
    """Properly aligned register should not trigger alignment warning."""
    registers = [{
        'name': 'TEST_REG', 'offset': 4, 'width': 32, 'access': 'rw',
        'fields': []
    }]
    result = validate_registers(registers)
    assert not any(w['rule'] == 'address_alignment' for w in result['warnings'])


def test_summary_counts_match(sample_sensor_rdl):
    """Summary counts should reflect actual error and warning lists."""
    parsed = parse_rdl(sample_sensor_rdl)
    result = validate_registers(parsed['registers'])
    assert result['summary']['error_count'] == len(result['errors'])
    assert result['summary']['warning_count'] == len(result['warnings'])
    assert result['summary']['total_registers'] == len(parsed['registers'])


def test_empty_registers_passes():
    """Empty register list should return passed status."""
    result = validate_registers([])
    assert result['status'] == 'passed'
    assert result['summary']['total_registers'] == 0
