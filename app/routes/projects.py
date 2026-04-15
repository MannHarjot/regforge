from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from app.extensions import db
from app.models import Project, Version

projects_bp = Blueprint('projects', __name__)


@projects_bp.route('/projects/new', methods=['GET', 'POST'])
def create_project():
    """GET: show create form. POST: create project, redirect to project page."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()

        if not name:
            flash('Project name is required.', 'error')
            return render_template('project_form.html', action='create'), 400

        existing = Project.query.filter_by(name=name).first()
        if existing:
            flash(f'A project named "{name}" already exists.', 'error')
            return render_template('project_form.html', action='create'), 400

        project = Project(name=name, description=description or None)
        db.session.add(project)
        db.session.commit()

        flash(f'Project "{name}" created successfully.', 'success')
        return redirect(url_for('projects.project_detail', project_id=project.id))

    return render_template('project_form.html', action='create')


@projects_bp.route('/projects/<project_id>')
def project_detail(project_id):
    """Show project details with version history list."""
    project = Project.query.get_or_404(project_id)
    versions = project.versions.order_by(Version.version_number.desc()).all()
    return render_template('project_detail.html', project=project, versions=versions)


@projects_bp.route('/projects/<project_id>/delete', methods=['POST'])
def delete_project(project_id):
    """Delete project and all versions. Redirect to dashboard."""
    project = Project.query.get_or_404(project_id)
    name = project.name
    db.session.delete(project)
    db.session.commit()
    flash(f'Project "{name}" deleted.', 'success')
    return redirect(url_for('main.dashboard'))
