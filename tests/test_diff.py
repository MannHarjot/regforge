import pytest
from app.services.diff_service import compute_diff


def _make_reg(name, offset=0, fields=None):
    return {'name': name, 'offset': offset, 'width': 32, 'access': 'rw',
            'description': '', 'fields': fields or []}


def _make_field(name, bit_high, bit_low, width=None, reset_value=0, access='rw'):
    if width is None:
        width = bit_high - bit_low + 1
    return {'name': name, 'bit_high': bit_high, 'bit_low': bit_low,
            'width': width, 'access': access, 'reset_value': reset_value,
            'description': '', 'is_reserved': False}


def test_added_register_detected():
    old = [_make_reg('REG_A', 0)]
    new = [_make_reg('REG_A', 0), _make_reg('REG_B', 4)]
    diff = compute_diff(old, new)
    assert 'REG_B' in [r['name'] for r in diff['added_registers']]
    assert diff['summary']['registers_added'] == 1


def test_removed_register_detected():
    old = [_make_reg('REG_A', 0), _make_reg('REG_B', 4)]
    new = [_make_reg('REG_A', 0)]
    diff = compute_diff(old, new)
    assert 'REG_B' in [r['name'] for r in diff['removed_registers']]
    assert diff['summary']['registers_removed'] == 1


def test_modified_field_width_detected():
    old_field = _make_field('gain', 7, 0, width=8)
    new_field = _make_field('gain', 9, 0, width=10)
    old = [_make_reg('REG_A', 0, [old_field])]
    new = [_make_reg('REG_A', 0, [new_field])]
    diff = compute_diff(old, new)
    assert len(diff['modified_registers']) == 1
    changes = diff['modified_registers'][0]['changes']
    assert any(
        c['type'] == 'field_modified' and c['attribute'] == 'width'
        for c in changes
    )


def test_modified_field_reset_value_detected():
    old_field = _make_field('ctrl', 7, 0, reset_value=0x00)
    new_field = _make_field('ctrl', 7, 0, reset_value=0xFF)
    old = [_make_reg('REG_A', 0, [old_field])]
    new = [_make_reg('REG_A', 0, [new_field])]
    diff = compute_diff(old, new)
    changes = diff['modified_registers'][0]['changes']
    assert any(
        c['type'] == 'field_modified' and c['attribute'] == 'reset_value'
        for c in changes
    )


def test_field_added_detected():
    old = [_make_reg('REG_A', 0, [])]
    new_field = _make_field('new_ctrl', 7, 0)
    new = [_make_reg('REG_A', 0, [new_field])]
    diff = compute_diff(old, new)
    changes = diff['modified_registers'][0]['changes']
    assert any(c['type'] == 'field_added' and c['field'] == 'new_ctrl' for c in changes)


def test_field_removed_detected():
    old_field = _make_field('old_ctrl', 7, 0)
    old = [_make_reg('REG_A', 0, [old_field])]
    new = [_make_reg('REG_A', 0, [])]
    diff = compute_diff(old, new)
    changes = diff['modified_registers'][0]['changes']
    assert any(c['type'] == 'field_removed' and c['field'] == 'old_ctrl' for c in changes)


def test_identical_versions_empty_diff():
    regs = [_make_reg('REG_A', 0, [_make_field('ctrl', 7, 0)])]
    diff = compute_diff(regs, regs)
    assert len(diff['added_registers']) == 0
    assert len(diff['removed_registers']) == 0
    assert len(diff['modified_registers']) == 0
    assert 'REG_A' in diff['unchanged_registers']


def test_empty_to_empty_diff():
    diff = compute_diff([], [])
    assert diff['summary']['registers_added'] == 0
    assert diff['summary']['registers_removed'] == 0
    assert diff['summary']['registers_modified'] == 0


def test_empty_to_populated_diff():
    new = [_make_reg('REG_A', 0), _make_reg('REG_B', 4)]
    diff = compute_diff([], new)
    assert diff['summary']['registers_added'] == 2
    assert diff['summary']['registers_removed'] == 0


def test_populated_to_empty_diff():
    old = [_make_reg('REG_A', 0), _make_reg('REG_B', 4)]
    diff = compute_diff(old, [])
    assert diff['summary']['registers_added'] == 0
    assert diff['summary']['registers_removed'] == 2


def test_summary_total_field_changes():
    old = [_make_reg('REG_A', 0, [_make_field('f1', 7, 0, reset_value=0)])]
    new = [_make_reg('REG_A', 0, [_make_field('f1', 7, 0, reset_value=99)])]
    diff = compute_diff(old, new)
    assert diff['summary']['total_field_changes'] >= 1


def test_unchanged_registers_listed():
    regs = [_make_reg('REG_A', 0), _make_reg('REG_B', 4)]
    diff = compute_diff(regs, regs)
    assert 'REG_A' in diff['unchanged_registers']
    assert 'REG_B' in diff['unchanged_registers']
