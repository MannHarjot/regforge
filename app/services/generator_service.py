import os
from datetime import datetime
from jinja2 import Environment, FileSystemLoader


def _field_mask(field_width: int, bit_low: int, reg_width: int) -> str:
    """Compute a hex field mask string: ((1 << width) - 1) << bit_low."""
    mask = ((1 << field_width) - 1) << bit_low
    mask &= (1 << reg_width) - 1
    nibbles = (reg_width + 3) // 4
    return f'{mask:0{nibbles}X}'


def _get_template_env():
    template_dir = os.path.join(os.path.dirname(__file__), '..', 'templates', 'codegen')
    env = Environment(loader=FileSystemLoader(template_dir), keep_trailing_newline=True)
    env.globals['field_mask'] = _field_mask
    env.globals['to_bin'] = lambda value, width: format(value, f'0{width}b')
    return env


def generate_c_header(project_name: str, version: int, registers: list) -> str:
    """Generate C/C++ header file from register data."""
    env = _get_template_env()
    template = env.get_template('c_header.h.j2')
    return template.render(
        project_name=project_name,
        version=version,
        registers=registers,
        timestamp=datetime.utcnow().isoformat()
    )


def generate_vhdl_package(project_name: str, version: int, registers: list) -> str:
    """Generate VHDL register package from register data."""
    env = _get_template_env()
    template = env.get_template('vhdl_package.vhd.j2')
    return template.render(
        project_name=project_name,
        version=version,
        registers=registers,
        timestamp=datetime.utcnow().isoformat()
    )


def generate_html_doc(project_name: str, version: int, registers: list) -> str:
    """Generate standalone HTML documentation from register data."""
    env = _get_template_env()
    template = env.get_template('html_doc.html.j2')
    return template.render(
        project_name=project_name,
        version=version,
        registers=registers,
        timestamp=datetime.utcnow().isoformat()
    )
