import io
import pytest


def test_dashboard_loads(client):
    """Dashboard page returns 200 with RegForge branding."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'RegForge' in response.data


def test_create_project_get(client):
    """GET /projects/new returns the create form."""
    response = client.get('/projects/new')
    assert response.status_code == 200
    assert b'New Project' in response.data or b'Project Name' in response.data


def test_create_project_post(client):
    """POST to /projects/new creates a project and redirects."""
    response = client.post('/projects/new', data={
        'name': 'route_test_project',
        'description': 'Test'
    })
    assert response.status_code in (302, 200)


def test_create_project_duplicate_name(client):
    """Creating two projects with the same name should return an error."""
    client.post('/projects/new', data={'name': 'dup_project'})
    response = client.post('/projects/new', data={'name': 'dup_project'})
    assert response.status_code in (400, 200)
    assert b'already exists' in response.data


def test_create_project_empty_name(client):
    """Creating a project with empty name should return an error."""
    response = client.post('/projects/new', data={'name': ''})
    assert response.status_code in (400, 200)
    assert b'required' in response.data.lower()


def test_project_detail_not_found(client):
    """Requesting a non-existent project should return 404."""
    response = client.get('/projects/nonexistent-id-12345')
    assert response.status_code == 404


def test_upload_page_loads(client, sample_project_with_version):
    """Upload page for a real project should return 200."""
    project_id, _ = sample_project_with_version
    response = client.get(f'/projects/{project_id}/upload')
    assert response.status_code == 200
    assert b'upload' in response.data.lower() or b'SystemRDL' in response.data


def test_project_detail_shows_version(client, sample_project_with_version):
    """Project detail page should show the uploaded version."""
    project_id, _ = sample_project_with_version
    response = client.get(f'/projects/{project_id}')
    assert response.status_code == 200
    assert b'Version 1' in response.data or b'v1' in response.data


def test_register_browser_loads(client, sample_project_with_version):
    """Register browser page should return 200."""
    project_id, version_number = sample_project_with_version
    response = client.get(f'/projects/{project_id}/v/{version_number}/registers')
    assert response.status_code == 200


def test_validation_report_loads(client, sample_project_with_version):
    """Validation report page should return 200."""
    project_id, version_number = sample_project_with_version
    response = client.get(f'/projects/{project_id}/v/{version_number}/validation')
    assert response.status_code == 200
    assert b'Validation' in response.data


def test_download_c_header(client, sample_project_with_version):
    """C header download should return file with #ifndef guard."""
    project_id, version_number = sample_project_with_version
    response = client.get(f'/projects/{project_id}/v/{version_number}/generate/c-header')
    assert response.status_code == 200
    assert b'#ifndef' in response.data
    assert b'#endif' in response.data


def test_download_vhdl(client, sample_project_with_version):
    """VHDL download should return a valid package file."""
    project_id, version_number = sample_project_with_version
    response = client.get(f'/projects/{project_id}/v/{version_number}/generate/vhdl')
    assert response.status_code == 200
    assert b'package' in response.data
    assert b'library ieee' in response.data


def test_download_html_doc(client, sample_project_with_version):
    """HTML doc download should return valid HTML."""
    project_id, version_number = sample_project_with_version
    response = client.get(f'/projects/{project_id}/v/{version_number}/generate/html-doc')
    assert response.status_code == 200
    assert b'<html' in response.data


def test_download_page_loads(client, sample_project_with_version):
    """Download page with previews should return 200."""
    project_id, version_number = sample_project_with_version
    response = client.get(f'/projects/{project_id}/v/{version_number}/generate')
    assert response.status_code == 200
    assert b'Download' in response.data


def test_download_invalid_artifact_type(client, sample_project_with_version):
    """Unknown artifact type should return 404."""
    project_id, version_number = sample_project_with_version
    response = client.get(f'/projects/{project_id}/v/{version_number}/generate/python')
    assert response.status_code == 404


def test_upload_invalid_rdl(client, sample_project_with_version):
    """Uploading garbage as .rdl should return error response."""
    project_id, _ = sample_project_with_version
    response = client.post(
        f'/projects/{project_id}/upload',
        data={'file': (io.BytesIO(b'this is not valid rdl at all!!!'), 'bad.rdl')},
        content_type='multipart/form-data'
    )
    assert b'error' in response.data.lower() or b'parse' in response.data.lower() or response.status_code == 400


def test_upload_wrong_extension(client, sample_project_with_version):
    """Uploading a non-.rdl file should return an error."""
    project_id, _ = sample_project_with_version
    response = client.post(
        f'/projects/{project_id}/upload',
        data={'file': (io.BytesIO(b'some content'), 'registers.txt')},
        content_type='multipart/form-data'
    )
    assert response.status_code in (400, 200)
    assert b'.rdl' in response.data or b'error' in response.data.lower()


def test_diff_viewer_loads(client, sample_project_with_version):
    """Diff page should load (may show 'need at least two versions')."""
    project_id, _ = sample_project_with_version
    response = client.get(f'/projects/{project_id}/diff')
    assert response.status_code == 200
