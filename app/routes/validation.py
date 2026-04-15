from flask import Blueprint, render_template
from app.models import Project, Version

validation_bp = Blueprint('validation', __name__)


@validation_bp.route('/projects/<project_id>/v/<int:version_number>/validation')
def validation_report(project_id, version_number):
    """Show validation results — errors and warnings grouped by severity."""
    project = Project.query.get_or_404(project_id)
    version = Version.query.filter_by(
        project_id=project_id,
        version_number=version_number
    ).first_or_404()

    report = version.validation_report or {
        'status': version.validation_status,
        'errors': [],
        'warnings': [],
        'summary': {'total_registers': 0, 'total_fields': 0, 'error_count': 0, 'warning_count': 0}
    }

    return render_template(
        'validation_report.html',
        project=project,
        version=version,
        report=report
    )
