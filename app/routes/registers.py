from flask import Blueprint, render_template, request
from app.models import Project, Version, Register
from app.models.field import Field

registers_bp = Blueprint('registers', __name__)


@registers_bp.route('/projects/<project_id>/v/<int:version_number>/registers')
def register_browser(project_id, version_number):
    """Show register tree on left, field detail on right."""
    project = Project.query.get_or_404(project_id)
    version = Version.query.filter_by(
        project_id=project_id,
        version_number=version_number
    ).first_or_404()

    registers = version.registers.order_by(Register.offset).all()
    selected_name = request.args.get('register')
    selected_register = None

    if selected_name:
        selected_register = Register.query.filter_by(
            version_id=version.id,
            name=selected_name
        ).first()
    elif registers:
        selected_register = registers[0]

    return render_template(
        'register_browser.html',
        project=project,
        version=version,
        registers=registers,
        selected_register=selected_register
    )


@registers_bp.route('/projects/<project_id>/v/<int:version_number>/registers/<register_name>')
def register_detail(project_id, version_number, register_name):
    """Show single register with full field table and bit map visualization."""
    project = Project.query.get_or_404(project_id)
    version = Version.query.filter_by(
        project_id=project_id,
        version_number=version_number
    ).first_or_404()

    register = Register.query.filter_by(
        version_id=version.id,
        name=register_name
    ).first_or_404()

    registers = version.registers.order_by(Register.offset).all()

    return render_template(
        'register_browser.html',
        project=project,
        version=version,
        registers=registers,
        selected_register=register
    )
