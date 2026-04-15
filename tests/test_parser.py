import pytest
from app.services.parser_service import parse_rdl


def test_parse_sensor_module(sample_sensor_rdl):
    """Parse sensor_module.rdl and verify top-level structure."""
    result = parse_rdl(sample_sensor_rdl)
    assert result['addrmap_name'] == 'sensor_module'
    assert len(result['registers']) == 4


def test_parse_register_offsets(sample_sensor_rdl):
    """Verify each register has the correct address offset."""
    result = parse_rdl(sample_sensor_rdl)
    regs = {r['name']: r for r in result['registers']}
    assert regs['SENSOR_CTRL']['offset'] == 0x0000
    assert regs['EXPOSURE_TIME']['offset'] == 0x0004
    assert regs['SENSOR_STATUS']['offset'] == 0x0008
    assert regs['FRAME_CONFIG']['offset'] == 0x000C


def test_parse_field_details(sample_sensor_rdl):
    """Verify field bit positions, widths, and reset values."""
    result = parse_rdl(sample_sensor_rdl)
    ctrl = next(r for r in result['registers'] if r['name'] == 'SENSOR_CTRL')
    gain = next(f for f in ctrl['fields'] if f['name'] == 'gain_value')
    assert gain['bit_high'] == 7
    assert gain['bit_low'] == 0
    assert gain['width'] == 8
    assert gain['reset_value'] == 0x10


def test_parse_access_types(sample_sensor_rdl):
    """Verify read-only registers are correctly identified."""
    result = parse_rdl(sample_sensor_rdl)
    status = next(r for r in result['registers'] if r['name'] == 'SENSOR_STATUS')
    assert status['access'] == 'r'


def test_parse_comms_controller(sample_comms_rdl):
    """Parse comms_controller.rdl and verify register count."""
    result = parse_rdl(sample_comms_rdl)
    assert result['addrmap_name'] == 'comms_controller'
    assert len(result['registers']) == 6


def test_parse_invalid_rdl():
    """Verify parser raises ValueError on invalid SystemRDL."""
    with pytest.raises(ValueError, match='SystemRDL compile error'):
        parse_rdl("this is not valid systemrdl content at all")


def test_parse_empty_content():
    """Verify parser raises ValueError on empty string."""
    with pytest.raises(ValueError):
        parse_rdl("")


def test_parse_whitespace_only():
    """Verify parser raises ValueError on whitespace-only string."""
    with pytest.raises(ValueError):
        parse_rdl("   \n   ")


def test_parse_fields_have_required_keys(sample_sensor_rdl):
    """Every field dict must have all required keys."""
    result = parse_rdl(sample_sensor_rdl)
    required = {'name', 'bit_high', 'bit_low', 'width', 'access', 'reset_value', 'is_reserved'}
    for reg in result['registers']:
        for field in reg['fields']:
            missing = required - set(field.keys())
            assert not missing, f"Field {field.get('name')} missing keys: {missing}"


def test_parse_registers_have_required_keys(sample_sensor_rdl):
    """Every register dict must have all required keys."""
    result = parse_rdl(sample_sensor_rdl)
    required = {'name', 'offset', 'width', 'access', 'fields'}
    for reg in result['registers']:
        missing = required - set(reg.keys())
        assert not missing, f"Register {reg.get('name')} missing keys: {missing}"
