import io
import os
import pytest
from app import create_app
from app.extensions import db as _db


@pytest.fixture(scope='session')
def app():
    app = create_app('testing')
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    with app.app_context():
        _db.create_all()
        yield _db
        _db.session.rollback()
        for table in reversed(_db.metadata.sorted_tables):
            _db.session.execute(table.delete())
        _db.session.commit()


@pytest.fixture
def sample_sensor_rdl():
    rdl_path = os.path.join(os.path.dirname(__file__), '..', 'sample_rdl', 'sensor_module.rdl')
    with open(rdl_path, 'r') as f:
        return f.read()


@pytest.fixture
def sample_comms_rdl():
    rdl_path = os.path.join(os.path.dirname(__file__), '..', 'sample_rdl', 'comms_controller.rdl')
    with open(rdl_path, 'r') as f:
        return f.read()


@pytest.fixture
def sample_project_with_version(client, sample_sensor_rdl):
    """Create a project and upload sample RDL. Return (project_id, version_number)."""
    # Create project
    resp = client.post('/projects/new', data={
        'name': 'test_sensor_project',
        'description': 'Test project for sensor module'
    }, follow_redirects=False)

    # Get project from DB
    with client.application.app_context():
        from app.models import Project
        project = Project.query.filter_by(name='test_sensor_project').first()
        assert project is not None, "Project was not created"
        project_id = project.id

    # Upload RDL
    client.post(
        f'/projects/{project_id}/upload',
        data={'file': (io.BytesIO(sample_sensor_rdl.encode('utf-8')), 'sensor_module.rdl')},
        content_type='multipart/form-data',
        follow_redirects=False
    )

    return project_id, 1
