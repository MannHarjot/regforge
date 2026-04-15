def compute_diff(old_registers: list, new_registers: list) -> dict:
    """
    Compare two versions of register maps and return a structured diff.
    """
    old_map = {r['name']: r for r in old_registers}
    new_map = {r['name']: r for r in new_registers}

    old_names = set(old_map.keys())
    new_names = set(new_map.keys())

    added_names = new_names - old_names
    removed_names = old_names - new_names
    common_names = old_names & new_names

    added_registers = []
    for name in sorted(added_names):
        reg = new_map[name]
        added_registers.append({
            'name': name,
            'offset': reg.get('offset', 0),
            'field_count': len(reg.get('fields', []))
        })

    removed_registers = []
    for name in sorted(removed_names):
        reg = old_map[name]
        removed_registers.append({
            'name': name,
            'offset': reg.get('offset', 0)
        })

    modified_registers = []
    unchanged_registers = []

    for name in sorted(common_names):
        old_reg = old_map[name]
        new_reg = new_map[name]
        changes = _diff_register(old_reg, new_reg)

        if changes:
            modified_registers.append({
                'name': name,
                'changes': changes
            })
        else:
            unchanged_registers.append(name)

    total_field_changes = sum(len(r['changes']) for r in modified_registers)

    return {
        'added_registers': added_registers,
        'removed_registers': removed_registers,
        'modified_registers': modified_registers,
        'unchanged_registers': unchanged_registers,
        'summary': {
            'registers_added': len(added_registers),
            'registers_removed': len(removed_registers),
            'registers_modified': len(modified_registers),
            'registers_unchanged': len(unchanged_registers),
            'total_field_changes': total_field_changes
        }
    }


def _diff_register(old_reg: dict, new_reg: dict) -> list:
    """Compare two register dicts and return list of change dicts."""
    changes = []

    old_fields = {f['name']: f for f in old_reg.get('fields', [])}
    new_fields = {f['name']: f for f in new_reg.get('fields', [])}

    old_field_names = set(old_fields.keys())
    new_field_names = set(new_fields.keys())

    # Added fields
    for name in sorted(new_field_names - old_field_names):
        f = new_fields[name]
        changes.append({
            'type': 'field_added',
            'field': name,
            'details': {
                'bit_high': f.get('bit_high'),
                'bit_low': f.get('bit_low'),
                'width': f.get('width'),
                'access': f.get('access'),
                'reset_value': f.get('reset_value')
            }
        })

    # Removed fields
    for name in sorted(old_field_names - new_field_names):
        changes.append({
            'type': 'field_removed',
            'field': name
        })

    # Modified fields
    for name in sorted(old_field_names & new_field_names):
        old_f = old_fields[name]
        new_f = new_fields[name]
        attrs = ['bit_high', 'bit_low', 'width', 'access', 'reset_value', 'description']
        for attr in attrs:
            old_val = old_f.get(attr)
            new_val = new_f.get(attr)
            if old_val != new_val:
                changes.append({
                    'type': 'field_modified',
                    'field': name,
                    'attribute': attr,
                    'old_value': old_val,
                    'new_value': new_val
                })

    # Register-level attribute changes
    reg_attrs = ['offset', 'width', 'access', 'description']
    for attr in reg_attrs:
        old_val = old_reg.get(attr)
        new_val = new_reg.get(attr)
        if old_val != new_val:
            changes.append({
                'type': 'register_modified',
                'field': None,
                'attribute': attr,
                'old_value': old_val,
                'new_value': new_val
            })

    return changes
