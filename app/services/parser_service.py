import os
import tempfile
import systemrdl
from systemrdl.node import RegNode, FieldNode, AddrmapNode


def parse_rdl(rdl_content: str) -> dict:
    """
    Parse SystemRDL content and return structured register data.

    SystemRDL compiler requires a file path, so write content to a temp file,
    parse it, then clean up.

    Returns:
        {
            "addrmap_name": "sensor_module",
            "registers": [...]
        }

    Raises:
        ValueError: If SystemRDL content has syntax errors.
    """
    if not rdl_content or not rdl_content.strip():
        raise ValueError("SystemRDL content is empty")

    with tempfile.NamedTemporaryFile(mode='w', suffix='.rdl', delete=False) as f:
        f.write(rdl_content)
        temp_path = f.name

    try:
        rdlc = systemrdl.RDLCompiler()
        rdlc.compile_file(temp_path)
        root = rdlc.elaborate()

        # The elaborated root is always '$root'. The actual top-level addrmap
        # is its first child. Fall back to '$root' if there are no children.
        top = root
        for child in root.children():
            if isinstance(child, AddrmapNode):
                top = child
                break

        registers = []
        _walk_node(top, registers)

        return {
            "addrmap_name": top.inst_name,
            "registers": registers
        }
    except systemrdl.RDLCompileError as e:
        raise ValueError(f"SystemRDL compile error: {str(e)}")
    finally:
        os.unlink(temp_path)


def _walk_node(node, registers: list, base_offset: int = 0):
    """Recursively walk the node tree, collecting register definitions."""
    for child in node.children():
        if isinstance(child, RegNode):
            reg_data = _extract_register(child, base_offset)
            registers.append(reg_data)
        elif isinstance(child, AddrmapNode):
            _walk_node(child, registers, base_offset + child.address_offset)


def _extract_register(reg_node: RegNode, base_offset: int = 0) -> dict:
    """Extract register data from a RegNode."""
    # Determine access type — RegNode uses has_sw_readable / has_sw_writable
    is_readable = reg_node.has_sw_readable
    is_writable = reg_node.has_sw_writable
    if is_readable and is_writable:
        access = 'rw'
    elif is_readable:
        access = 'r'
    elif is_writable:
        access = 'w'
    else:
        access = 'rw'

    fields = []
    for field in reg_node.fields():
        if isinstance(field, FieldNode):
            fields.append(_extract_field(field))

    # Sort fields by bit_high descending
    fields.sort(key=lambda f: f['bit_high'], reverse=True)

    return {
        'name': reg_node.inst_name.upper(),
        'offset': base_offset + reg_node.address_offset,
        'width': reg_node.size * 8,  # size is in bytes; convert to bits
        'access': access,
        'description': reg_node.get_property('desc') or '',
        'fields': fields
    }


def _extract_field(field_node: FieldNode) -> dict:
    """Extract field data from a FieldNode."""
    is_readable = field_node.is_sw_readable
    is_writable = field_node.is_sw_writable
    if is_readable and is_writable:
        access = 'rw'
    elif is_readable:
        access = 'r'
    elif is_writable:
        access = 'w'
    else:
        access = 'rw'

    reset_value = field_node.get_property('reset')
    if reset_value is not None:
        reset_value = int(reset_value)

    name = field_node.inst_name
    is_reserved = name.lower().startswith('reserved') or name.lower() == 'rsvd'

    return {
        'name': name,
        'bit_high': field_node.high,
        'bit_low': field_node.low,
        'width': field_node.width,
        'access': access,
        'reset_value': reset_value,
        'description': field_node.get_property('desc') or '',
        'is_reserved': is_reserved
    }
