from flask import Blueprint, render_template
from app.models import Project

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def dashboard():
    """Home page — list all projects with latest version info."""
    projects = Project.query.order_by(Project.updated_at.desc()).all()
    return render_template('dashboard.html', projects=projects)
