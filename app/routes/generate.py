from flask import Blueprint, render_template, Response, abort
from app.models import Project, Version, Register
from app.services.generator_service import (
    generate_c_header,
    generate_vhdl_package,
    generate_html_doc
)

generate_bp = Blueprint('generate', __name__)

ARTIFACT_CONFIGS = {
    'c-header': {
        'content_type': 'text/x-c; charset=utf-8',
        'extension': '_regs.h',
        'generator': generate_c_header,
        'label': 'C/C++ Header'
    },
    'vhdl': {
        'content_type': 'text/x-vhdl; charset=utf-8',
        'extension': '_regs_pkg.vhd',
        'generator': generate_vhdl_package,
        'label': 'VHDL Package'
    },
    'html-doc': {
        'content_type': 'text/html; charset=utf-8',
        'extension': '_register_map.html',
        'generator': generate_html_doc,
        'label': 'HTML Documentation'
    }
}


@generate_bp.route('/projects/<project_id>/v/<int:version_number>/generate/<artifact_type>')
def download_artifact(project_id, version_number, artifact_type):
    """Generate and download a code artifact."""
    if artifact_type not in ARTIFACT_CONFIGS:
        abort(404)

    project = Project.query.get_or_404(project_id)
    version = Version.query.filter_by(
        project_id=project_id,
        version_number=version_number
    ).first_or_404()

    config = ARTIFACT_CONFIGS[artifact_type]
    registers = _load_registers(version)

    content = config['generator'](project.name, version_number, registers)
    filename = f"{project.name}{config['extension']}"

    return Response(
        content,
        mimetype=config['content_type'],
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"'
        }
    )


@generate_bp.route('/projects/<project_id>/v/<int:version_number>/generate')
def download_page(project_id, version_number):
    """Show download page with file previews."""
    project = Project.query.get_or_404(project_id)
    version = Version.query.filter_by(
        project_id=project_id,
        version_number=version_number
    ).first_or_404()

    registers = _load_registers(version)
    previews = {}

    for artifact_type, config in ARTIFACT_CONFIGS.items():
        content = config['generator'](project.name, version_number, registers)
        lines = content.splitlines()
        previews[artifact_type] = {
            'label': config['label'],
            'preview': '\n'.join(lines[:30]),
            'total_lines': len(lines)
        }

    return render_template(
        'download.html',
        project=project,
        version=version,
        previews=previews,
        artifact_types=ARTIFACT_CONFIGS
    )


def _load_registers(version: Version) -> list:
    """Convert DB register/field rows to plain dicts for generators."""
    result = []
    for reg in version.registers.order_by(Register.offset).all():
        fields = []
        for f in reg.fields_ordered():
            fields.append({
                'name': f.name,
                'bit_high': f.bit_high,
                'bit_low': f.bit_low,
                'width': f.width,
                'access': f.access_type,
                'reset_value': f.reset_value,
                'description': f.description,
                'is_reserved': f.is_reserved
            })
        result.append({
            'name': reg.name,
            'offset': reg.offset,
            'width': reg.width,
            'access': reg.access_type,
            'description': reg.description,
            'fields': fields
        })
    return result
