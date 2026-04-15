import pytest
from app.services.generator_service import (
    generate_c_header,
    generate_vhdl_package,
    generate_html_doc
)

SAMPLE_REGISTERS = [
    {
        'name': 'SENSOR_CTRL',
        'offset': 0x0000,
        'width': 32,
        'access': 'rw',
        'description': 'Main sensor control register',
        'fields': [
            {
                'name': 'gain_value',
                'bit_high': 7,
                'bit_low': 0,
                'width': 8,
                'access': 'rw',
                'reset_value': 0x10,
                'description': 'Sensor gain 0-255',
                'is_reserved': False
            },
            {
                'name': 'sensor_enable',
                'bit_high': 8,
                'bit_low': 8,
                'width': 1,
                'access': 'rw',
                'reset_value': 0,
                'description': '1=on, 0=off',
                'is_reserved': False
            },
            {
                'name': 'reserved',
                'bit_high': 31,
                'bit_low': 9,
                'width': 23,
                'access': 'r',
                'reset_value': None,
                'description': '',
                'is_reserved': True
            }
        ]
    },
    {
        'name': 'EXPOSURE_TIME',
        'offset': 0x0004,
        'width': 32,
        'access': 'rw',
        'description': 'Exposure time configuration',
        'fields': [
            {
                'name': 'exposure_us',
                'bit_high': 15,
                'bit_low': 0,
                'width': 16,
                'access': 'rw',
                'reset_value': 0x03E8,
                'description': 'Exposure in microseconds',
                'is_reserved': False
            }
        ]
    }
]


class TestCHeader:
    def test_include_guard_present(self):
        """Generated C header must have a proper #ifndef guard."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert '#ifndef TEST_MODULE_REGS_H' in output
        assert '#define TEST_MODULE_REGS_H' in output
        assert '#endif' in output

    def test_includes_stdint(self):
        """Must include stdint.h."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert '#include <stdint.h>' in output

    def test_register_offsets_present(self):
        """All register offset defines must appear."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert 'TEST_MODULE_SENSOR_CTRL_OFFSET' in output
        assert 'TEST_MODULE_EXPOSURE_TIME_OFFSET' in output
        assert '0x0000' in output
        assert '0x0004' in output

    def test_field_shift_mask_present(self):
        """Field SHIFT, WIDTH, MASK defines must be generated for non-reserved fields."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert 'SENSOR_CTRL_GAIN_VALUE_SHIFT' in output
        assert 'SENSOR_CTRL_GAIN_VALUE_MASK' in output
        assert 'SENSOR_CTRL_GAIN_VALUE_WIDTH' in output

    def test_reserved_fields_excluded(self):
        """Reserved fields should NOT appear in C header defines."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert 'SENSOR_CTRL_RESERVED_SHIFT' not in output

    def test_reset_value_present(self):
        """Fields with reset values should have a RESET define."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert 'GAIN_VALUE_RESET' in output
        assert '0x10' in output

    def test_helper_macros_present(self):
        """REGFORGE_FIELD_GET and REGFORGE_FIELD_SET must be included."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert 'REGFORGE_FIELD_GET' in output
        assert 'REGFORGE_FIELD_SET' in output

    def test_empty_registers_valid_output(self):
        """Empty register list should still produce a valid header."""
        output = generate_c_header('empty_mod', 1, [])
        assert '#ifndef EMPTY_MOD_REGS_H' in output
        assert '#endif' in output

    def test_generation_timestamp_in_header(self):
        """Generated header should contain a generation timestamp."""
        output = generate_c_header('test_module', 1, SAMPLE_REGISTERS)
        assert 'Generated:' in output


class TestVHDLPackage:
    def test_package_structure(self):
        """VHDL output must form a valid package structure."""
        output = generate_vhdl_package('test_module', 1, SAMPLE_REGISTERS)
        assert 'package test_module_regs_pkg is' in output
        assert 'end package test_module_regs_pkg;' in output

    def test_ieee_libraries(self):
        """Must include required IEEE library declarations."""
        output = generate_vhdl_package('test_module', 1, SAMPLE_REGISTERS)
        assert 'library ieee;' in output
        assert 'use ieee.std_logic_1164.all;' in output
        assert 'use ieee.numeric_std.all;' in output

    def test_offset_constants_present(self):
        """Register offset constants must appear."""
        output = generate_vhdl_package('test_module', 1, SAMPLE_REGISTERS)
        assert 'SENSOR_CTRL_OFFSET' in output
        assert 'EXPOSURE_TIME_OFFSET' in output

    def test_field_constants_present(self):
        """Field HIGH/LOW/WIDTH constants must appear for non-reserved fields."""
        output = generate_vhdl_package('test_module', 1, SAMPLE_REGISTERS)
        assert 'SENSOR_CTRL_GAIN_VALUE_HIGH' in output
        assert 'SENSOR_CTRL_GAIN_VALUE_LOW' in output
        assert 'SENSOR_CTRL_GAIN_VALUE_WIDTH' in output

    def test_reset_constant_present(self):
        """Fields with reset values should have RESET constants."""
        output = generate_vhdl_package('test_module', 1, SAMPLE_REGISTERS)
        assert 'GAIN_VALUE_RESET' in output

    def test_empty_registers_valid_output(self):
        """Empty register list produces valid VHDL."""
        output = generate_vhdl_package('empty_mod', 1, [])
        assert 'package empty_mod_regs_pkg is' in output
        assert 'end package' in output


class TestHTMLDoc:
    def test_valid_html_structure(self):
        """Output must be valid HTML with html tag."""
        output = generate_html_doc('test_module', 1, SAMPLE_REGISTERS)
        assert '<html' in output
        assert '</html>' in output

    def test_all_registers_mentioned(self):
        """HTML doc must reference every register."""
        output = generate_html_doc('test_module', 1, SAMPLE_REGISTERS)
        assert 'SENSOR_CTRL' in output
        assert 'EXPOSURE_TIME' in output

    def test_project_name_in_title(self):
        """Project name must appear in the document."""
        output = generate_html_doc('test_module', 1, SAMPLE_REGISTERS)
        assert 'test_module' in output

    def test_register_offsets_shown(self):
        """Register offsets in hex should be visible."""
        output = generate_html_doc('test_module', 1, SAMPLE_REGISTERS)
        assert '0x0000' in output
        assert '0x0004' in output

    def test_empty_registers_valid_output(self):
        """Empty register list produces valid self-contained HTML."""
        output = generate_html_doc('empty_mod', 1, [])
        assert '<html' in output
        assert 'empty_mod' in output
