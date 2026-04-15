from flask import Blueprint, render_template, request
from app.models import Project, Version, Register
from app.services.diff_service import compute_diff

diff_bp = Blueprint('diff', __name__)


@diff_bp.route('/projects/<project_id>/diff')
def diff_viewer(project_id):
    """Show side-by-side diff between two versions."""
    project = Project.query.get_or_404(project_id)
    all_versions = project.versions.order_by(Version.version_number).all()

    if len(all_versions) < 2:
        return render_template(
            'diff_viewer.html',
            project=project,
            all_versions=all_versions,
            diff=None,
            old_version=None,
            new_version=None,
            error='Need at least two versions to compare.'
        )

    try:
        old_num = int(request.args.get('old', all_versions[-2].version_number))
        new_num = int(request.args.get('new', all_versions[-1].version_number))
    except (TypeError, ValueError):
        old_num = all_versions[-2].version_number
        new_num = all_versions[-1].version_number

    old_version = Version.query.filter_by(project_id=project_id, version_number=old_num).first()
    new_version = Version.query.filter_by(project_id=project_id, version_number=new_num).first()

    if not old_version or not new_version:
        return render_template(
            'diff_viewer.html',
            project=project,
            all_versions=all_versions,
            diff=None,
            old_version=None,
            new_version=None,
            error='One or both selected versions not found.'
        )

    old_regs = [_reg_to_dict(r) for r in old_version.registers.order_by(Register.offset).all()]
    new_regs = [_reg_to_dict(r) for r in new_version.registers.order_by(Register.offset).all()]

    diff = compute_diff(old_regs, new_regs)

    return render_template(
        'diff_viewer.html',
        project=project,
        all_versions=all_versions,
        diff=diff,
        old_version=old_version,
        new_version=new_version,
        error=None
    )


def _reg_to_dict(register):
    return {
        'name': register.name,
        'offset': register.offset,
        'width': register.width,
        'access': register.access_type,
        'description': register.description,
        'fields': [
            {
                'name': f.name,
                'bit_high': f.bit_high,
                'bit_low': f.bit_low,
                'width': f.width,
                'access': f.access_type,
                'reset_value': f.reset_value,
                'description': f.description,
                'is_reserved': f.is_reserved
            }
            for f in register.fields_ordered()
        ]
    }
