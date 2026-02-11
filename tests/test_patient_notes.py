"""Tests for the patient notes API endpoints."""

from fastapi.testclient import TestClient


def test_create_patient_note(client: TestClient, auth_token: str):
    # First, create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Test Patient", "date_of_birth": "1990-01-01", "mrn": "NOTE-TEST-001"},
    )
    assert patient_response.status_code == 201
    patient_id = patient_response.json()["id"]

    # Create a note for the patient
    response = client.post(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "taken_at": "2024-01-15T10:30:00Z",
            "content": "Patient reported feeling better after treatment.",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Patient reported feeling better after treatment."
    assert data["patient_id"] == patient_id
    assert "id" in data
    assert "created_at" in data


def test_create_note_for_nonexistent_patient(client: TestClient, auth_token: str):
    response = client.post(
        "/patients/nonexistent-id/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"taken_at": "2024-01-15T10:30:00Z", "content": "Test content"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found"


def test_list_patient_notes(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Note List Patient", "date_of_birth": "1985-05-15", "mrn": "NOTE-LIST-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create multiple notes
    note_data = [
        {"taken_at": "2024-01-01T10:00:00Z", "content": "First note"},
        {"taken_at": "2024-01-02T11:00:00Z", "content": "Second note"},
        {"taken_at": "2024-01-03T12:00:00Z", "content": "Third note"},
    ]

    for note in note_data:
        client.post(
            f"/patients/{patient_id}/notes",
            headers={"Authorization": f"Bearer {auth_token}"},
            json=note,
        )

    # List notes
    response = client.get(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["data"]) == 3
    # Notes should be ordered by taken_at descending
    assert data["data"][0]["content"] == "Third note"
    assert data["data"][1]["content"] == "Second note"
    assert data["data"][2]["content"] == "First note"


def test_list_notes_pagination(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Pagination Patient", "date_of_birth": "1990-01-01", "mrn": "NOTE-PAG-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create 5 notes
    for i in range(5):
        client.post(
            f"/patients/{patient_id}/notes",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "taken_at": f"2024-01-{i + 1:02d}T10:00:00Z",
                "content": f"Note {i + 1}",
            },
        )

    # Test pagination - first page
    response = client.get(
        f"/patients/{patient_id}/notes?skip=0&limit=2",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert len(data["data"]) == 2
    assert data["skip"] == 0
    assert data["limit"] == 2

    # Test pagination - second page
    response = client.get(
        f"/patients/{patient_id}/notes?skip=2&limit=2",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 5
    assert len(data["data"]) == 2


def test_list_notes_for_nonexistent_patient(client: TestClient, auth_token: str):
    response = client.get(
        "/patients/nonexistent-id/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found"


def test_delete_patient_note(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Delete Note Patient", "date_of_birth": "1980-03-20", "mrn": "NOTE-DEL-001"},
    )
    patient_id = patient_response.json()["id"]

    # Create a note
    note_response = client.post(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"taken_at": "2024-01-15T10:30:00Z", "content": "To be deleted"},
    )
    note_id = note_response.json()["id"]

    # Delete the note
    delete_response = client.delete(
        f"/patients/{patient_id}/notes/{note_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert delete_response.status_code == 204

    # Verify note is deleted
    list_response = client.get(
        f"/patients/{patient_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert list_response.json()["total"] == 0


def test_delete_nonexistent_note(client: TestClient, auth_token: str):
    # Create a patient
    patient_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Test Patient", "date_of_birth": "1990-01-01", "mrn": "NOTE-DEL-404"},
    )
    patient_id = patient_response.json()["id"]

    response = client.delete(
        f"/patients/{patient_id}/notes/nonexistent-id",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Note not found or does not belong to this patient"


def test_delete_note_wrong_patient(client: TestClient, auth_token: str):
    # Create two patients
    patient1_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Patient 1", "date_of_birth": "1990-01-01", "mrn": "NOTE-CROSS-001"},
    )
    patient1_id = patient1_response.json()["id"]

    patient2_response = client.post(
        "/patients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"name": "Patient 2", "date_of_birth": "1991-02-02", "mrn": "NOTE-CROSS-002"},
    )
    patient2_id = patient2_response.json()["id"]

    # Create a note for patient 1
    note_response = client.post(
        f"/patients/{patient1_id}/notes",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"taken_at": "2024-01-15T10:30:00Z", "content": "Patient 1's note"},
    )
    note_id = note_response.json()["id"]

    # Try to delete patient 1's note using patient 2's ID
    response = client.delete(
        f"/patients/{patient2_id}/notes/{note_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Note not found or does not belong to this patient"


def test_notes_require_authentication(client: TestClient):
    # All note endpoints should require authentication
    patient_id = "test-id"
    note_id = "test-note-id"

    # Create note
    response = client.post(
        f"/patients/{patient_id}/notes",
        json={"taken_at": "2024-01-15T10:30:00Z", "content": "Test"},
    )
    assert response.status_code == 401

    # List notes
    response = client.get(f"/patients/{patient_id}/notes")
    assert response.status_code == 401

    # Delete note
    response = client.delete(f"/patients/{patient_id}/notes/{note_id}")
    assert response.status_code == 401
