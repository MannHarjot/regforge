import hashlib
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.extensions import db
from app.models import Project, Version, Register, Field
from app.services.parser_service import parse_rdl
from app.services.validation_service import validate_registers

upload_bp = Blueprint('upload', __name__)


@upload_bp.route('/projects/<project_id>/upload', methods=['GET', 'POST'])
def upload_rdl(project_id):
    """
    GET: show upload form.
    POST: parse, validate, store, and redirect to register browser.
    """
    project = Project.query.get_or_404(project_id)

    if request.method == 'POST':
        uploaded_file = request.files.get('file')
        if not uploaded_file or not uploaded_file.filename:
            flash('No file selected.', 'error')
            return render_template('upload.html', project=project), 400

        if not uploaded_file.filename.endswith('.rdl'):
            flash('Only .rdl files are accepted.', 'error')
            return render_template('upload.html', project=project), 400

        rdl_content = uploaded_file.read().decode('utf-8', errors='replace')
        filename = uploaded_file.filename

        # Compute hash to detect duplicates
        file_hash = hashlib.sha256(rdl_content.encode('utf-8')).hexdigest()

        latest = project.versions.first()
        if latest and latest.rdl_file_hash == file_hash:
            flash('This file is identical to the latest version — no changes detected.', 'warning')
            return render_template('upload.html', project=project), 400

        # Parse
        try:
            parsed = parse_rdl(rdl_content)
        except ValueError as e:
            flash(f'Parse error: {str(e)}', 'error')
            return render_template('upload.html', project=project), 400

        # Validate
        validation_result = validate_registers(parsed['registers'])

        # Determine next version number
        last_version = project.versions.first()
        next_version_number = (last_version.version_number + 1) if last_version else 1

        # Create Version record
        version = Version(
            project_id=project.id,
            version_number=next_version_number,
            rdl_filename=filename,
            rdl_content=rdl_content,
            rdl_file_hash=file_hash,
            validation_status=validation_result['status'],
            validation_report=validation_result
        )
        db.session.add(version)
        db.session.flush()  # Get version.id

        # Create Register and Field records
        for reg_data in parsed['registers']:
            register = Register(
                version_id=version.id,
                name=reg_data['name'],
                offset=reg_data['offset'],
                width=reg_data['width'],
                access_type=reg_data['access'],
                description=reg_data.get('description') or None
            )
            db.session.add(register)
            db.session.flush()  # Get register.id

            for field_data in reg_data.get('fields', []):
                field = Field(
                    register_id=register.id,
                    name=field_data['name'],
                    bit_high=field_data['bit_high'],
                    bit_low=field_data['bit_low'],
                    width=field_data['width'],
                    access_type=field_data['access'],
                    reset_value=field_data.get('reset_value'),
                    description=field_data.get('description') or None,
                    is_reserved=field_data.get('is_reserved', False)
                )
                db.session.add(field)

        db.session.commit()

        status_msg = {
            'passed': 'passed validation',
            'passed_with_warnings': 'passed with warnings',
            'failed': 'failed validation'
        }.get(validation_result['status'], validation_result['status'])

        flash(
            f'Version {next_version_number} uploaded — validation {status_msg}. '
            f"{validation_result['summary']['error_count']} errors, "
            f"{validation_result['summary']['warning_count']} warnings.",
            'success' if validation_result['status'] != 'failed' else 'warning'
        )
        return redirect(url_for(
            'registers.register_browser',
            project_id=project.id,
            version_number=next_version_number
        ))

    return render_template('upload.html', project=project)
