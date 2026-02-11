def test_create_patient(client, auth_headers):
    response = client.post(
        "/patients",
        json={
            "name": "John Doe",
            "date_of_birth": "1990-01-15",
            "mrn": "MRN001",
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["date_of_birth"] == "1990-01-15"
    assert data["mrn"] == "MRN001"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_patient_duplicate_mrn(client, auth_headers):
    client.post(
        "/patients",
        json={
            "name": "John Doe",
            "date_of_birth": "1990-01-15",
            "mrn": "MRN001",
        },
        headers=auth_headers,
    )

    response = client.post(
        "/patients",
        json={
            "name": "Jane Doe",
            "date_of_birth": "1995-05-20",
            "mrn": "MRN001",
        },
        headers=auth_headers,
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Patient with this MRN already exists"


def test_create_patient_invalid_data(client, auth_headers):
    response = client.post(
        "/patients",
        json={
            "name": "",
            "date_of_birth": "invalid-date",
            "mrn": "MRN001",
        },
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_get_patient(client, auth_headers):
    create_response = client.post(
        "/patients",
        json={
            "name": "John Doe",
            "date_of_birth": "1990-01-15",
            "mrn": "MRN001",
        },
        headers=auth_headers,
    )
    patient_id = create_response.json()["id"]

    response = client.get(f"/patients/{patient_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == patient_id
    assert data["name"] == "John Doe"


def test_get_nonexistent_patient(client, auth_headers):
    response = client.get("/patients/nonexistent-id", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found"


def test_list_patients(client, auth_headers):
    client.post(
        "/patients",
        json={"name": "John Doe", "date_of_birth": "1990-01-15", "mrn": "MRN001"},
        headers=auth_headers,
    )
    client.post(
        "/patients",
        json={"name": "Jane Smith", "date_of_birth": "1985-03-22", "mrn": "MRN002"},
        headers=auth_headers,
    )

    response = client.get("/patients", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert "total" in data
    assert data["total"] == 2
    assert len(data["data"]) == 2


def test_list_patients_pagination(client, auth_headers):
    for i in range(15):
        client.post(
            "/patients",
            json={
                "name": f"Patient {i}",
                "date_of_birth": "1990-01-15",
                "mrn": f"MRN{i:03d}",
            },
            headers=auth_headers,
        )

    response = client.get("/patients?skip=0&limit=10", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 15
    assert len(data["data"]) == 10
    assert data["skip"] == 0
    assert data["limit"] == 10


def test_list_patients_sorting(client, auth_headers):
    client.post(
        "/patients",
        json={"name": "Alice", "date_of_birth": "1990-01-15", "mrn": "MRN001"},
        headers=auth_headers,
    )
    client.post(
        "/patients",
        json={"name": "Bob", "date_of_birth": "1985-03-22", "mrn": "MRN002"},
        headers=auth_headers,
    )

    response = client.get("/patients?sort_by=name&sort_dir=asc", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["data"][0]["name"] == "Alice"
    assert data["data"][1]["name"] == "Bob"


def test_list_patients_search(client, auth_headers):
    client.post(
        "/patients",
        json={"name": "John Doe", "date_of_birth": "1990-01-15", "mrn": "MRN001"},
        headers=auth_headers,
    )
    client.post(
        "/patients",
        json={"name": "Jane Smith", "date_of_birth": "1985-03-22", "mrn": "MRN002"},
        headers=auth_headers,
    )

    response = client.get("/patients?q=John", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["data"][0]["name"] == "John Doe"


def test_update_patient(client, auth_headers):
    create_response = client.post(
        "/patients",
        json={
            "name": "John Doe",
            "date_of_birth": "1990-01-15",
            "mrn": "MRN001",
        },
        headers=auth_headers,
    )
    patient_id = create_response.json()["id"]

    response = client.put(
        f"/patients/{patient_id}",
        json={"name": "John Updated"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "John Updated"
    assert data["date_of_birth"] == "1990-01-15"
    assert data["mrn"] == "MRN001"


def test_update_patient_mrn_conflict(client, auth_headers):
    client.post(
        "/patients",
        json={"name": "John Doe", "date_of_birth": "1990-01-15", "mrn": "MRN001"},
        headers=auth_headers,
    )
    create_response = client.post(
        "/patients",
        json={"name": "Jane Smith", "date_of_birth": "1985-03-22", "mrn": "MRN002"},
        headers=auth_headers,
    )
    patient_id = create_response.json()["id"]

    response = client.put(
        f"/patients/{patient_id}",
        json={"mrn": "MRN001"},
        headers=auth_headers,
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "Patient with this MRN already exists"


def test_update_nonexistent_patient(client, auth_headers):
    response = client.put(
        "/patients/nonexistent-id",
        json={"name": "Updated Name"},
        headers=auth_headers,
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found"


def test_delete_patient(client, auth_headers):
    create_response = client.post(
        "/patients",
        json={
            "name": "John Doe",
            "date_of_birth": "1990-01-15",
            "mrn": "MRN001",
        },
        headers=auth_headers,
    )
    patient_id = create_response.json()["id"]

    response = client.delete(f"/patients/{patient_id}", headers=auth_headers)
    assert response.status_code == 204

    get_response = client.get(f"/patients/{patient_id}", headers=auth_headers)
    assert get_response.status_code == 404


def test_delete_nonexistent_patient(client, auth_headers):
    response = client.delete("/patients/nonexistent-id", headers=auth_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found"
