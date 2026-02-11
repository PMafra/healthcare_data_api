"""Tests for Part 2 stretch goals (note types, file attachments, extra data)."""

from fastapi.testclient import TestClient


def test_create_note_with_note_type(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Type Test Patient", "date_of_birth": "1990-01-01", "mrn": "TYPE-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create a note with note_type
    response = client.post(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "taken_at": "2024-01-15T10:30:00Z",
            "content": "SOAP note content",
            "note_type": "SOAP",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["note_type"] == "SOAP"
    assert data["content"] == "SOAP note content"


def test_create_note_with_extra_data(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Extra Data Patient", "date_of_birth": "1985-05-15", "mrn": "EXTRA-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create a note with structured extra_data
    extra_data = {
        "vitals": {"bp": "120/80", "hr": 72, "temp": 98.6},
        "lab_results": {"wbc": 7000, "rbc": 5000000},
    }

    response = client.post(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "taken_at": "2024-01-15T10:30:00Z",
            "content": "Progress note with vitals",
            "note_type": "PROGRESS",
            "extra_data": extra_data,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["note_type"] == "PROGRESS"
    assert data["extra_data"] == extra_data
    assert data["extra_data"]["vitals"]["bp"] == "120/80"


def test_create_note_with_file_path(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "File Attachment Patient", "date_of_birth": "1980-03-20", "mrn": "FILE-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create a note with file attachment info
    response = client.post(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "taken_at": "2024-01-15T10:30:00Z",
            "content": "See attached lab results",
            "note_type": "PROCEDURE",
            "file_path": "/uploads/lab_results_2024_01_15.pdf",
            "file_type": "application/pdf",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["file_path"] == "/uploads/lab_results_2024_01_15.pdf"
    assert data["file_type"] == "application/pdf"


def test_filter_notes_by_type(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Filter Test Patient", "date_of_birth": "1990-01-01", "mrn": "FILTER-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create notes of different types
    note_types = ["SOAP", "PROGRESS", "ADMISSION", "DISCHARGE"]
    for note_type in note_types:
        client.post(
            f"/patients/{patient_id}/notes",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "taken_at": f"2024-01-0{note_types.index(note_type) + 1}T10:00:00Z",
                "content": f"{note_type} note",
                "note_type": note_type,
            },
        )

    # Filter by SOAP
    response = client.get(
        f"/patients/{patient_id}/notes?note_type=SOAP",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["data"][0]["note_type"] == "SOAP"

    # Filter by PROGRESS
    response = client.get(
        f"/patients/{patient_id}/notes?note_type=PROGRESS",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["data"][0]["note_type"] == "PROGRESS"

    # No filter - should return all
    response = client.get(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 4


def test_all_note_types_valid(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "All Types Patient", "date_of_birth": "1990-01-01", "mrn": "ALLTYPES-001"},
    )
    patient_id = patient_response.json()["id"]

    # Test all enum values are accepted
    valid_types = [
        "SOAP",
        "PROGRESS",
        "ADMISSION",
        "DISCHARGE",
        "CONSULTATION",
        "PROCEDURE",
        "OTHER",
    ]

    for note_type in valid_types:
        response = client.post(
            f"/patients/{patient_id}/notes",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "taken_at": "2024-01-15T10:30:00Z",
                "content": f"Note of type {note_type}",
                "note_type": note_type,
            },
        )
        assert response.status_code == 201
        assert response.json()["note_type"] == note_type


def test_create_note_optional_fields_null(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Optional Fields Patient", "date_of_birth": "1990-01-01", "mrn": "OPT-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create note without stretch goal fields (should still work)
    response = client.post(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "taken_at": "2024-01-15T10:30:00Z",
            "content": "Simple note without extra fields",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["note_type"] is None
    assert data["file_path"] is None
    assert data["file_type"] is None
    assert data["extra_data"] is None
