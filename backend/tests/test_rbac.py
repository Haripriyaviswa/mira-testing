"""Role-based access control and privilege-escalation protection."""
API = "/api/v1"


def make_manager(client, admin_headers, make_user, login, role_id, perm_id, codes, email="mgr@example.com"):
    """Create a custom role holding `codes` and a user with it; return their auth headers."""
    role = client.post(f"{API}/roles", headers=admin_headers,
                       json={"name": f"Custom {email}", "permission_ids": [perm_id[c] for c in codes]})
    assert role.status_code == 201, role.text
    client.post(f"{API}/users", headers=admin_headers, json={
        "email": email, "full_name": "Manager", "password": "Str0ng-password!", "role_ids": [role.json()["id"]]})
    return login(email, "Str0ng-password!")


def test_seed_creates_all_initial_roles(client, admin_headers):
    names = {r["name"] for r in client.get(f"{API}/roles", headers=admin_headers).json()}
    assert names == {"Super Admin", "Receptionist", "Doctor", "Nurse", "Pharmacist",
                     "Lab Technician", "Accountant", "Patient"}


def test_seed_is_idempotent(db):
    from app.services.seed_service import seed_roles_and_permissions
    again = seed_roles_and_permissions(db)
    assert again == {"permissions": 0, "roles": 0}


def test_super_admin_holds_every_permission(client, admin_headers):
    me = client.get(f"{API}/auth/me", headers=admin_headers).json()
    all_perms = client.get(f"{API}/permissions", headers=admin_headers).json()
    assert set(me["permissions"]) == {p["code"] for p in all_perms}


def test_non_admin_roles_cannot_reach_admin_endpoints(client, make_user, login):
    for role in ["Receptionist", "Doctor", "Nurse", "Pharmacist", "Lab Technician", "Accountant", "Patient"]:
        email = f"{role.lower().replace(' ', '')}@example.com"
        make_user(email, role)
        headers = login(email)
        assert client.get(f"{API}/users", headers=headers).status_code == 403, role
        assert client.get(f"{API}/permissions", headers=headers).status_code == 403, role
        assert client.post(f"{API}/roles", headers=headers, json={"name": "Hacker"}).status_code == 403, role
        assert client.put(f"{API}/roles/1/permissions", headers=headers, json={"permission_ids": []}).status_code == 403, role


def test_view_permission_does_not_allow_writes(client, admin_headers, make_user, login, role_id, perm_id):
    viewer = make_manager(client, admin_headers, make_user, login, role_id, perm_id, ["users.view"])
    assert client.get(f"{API}/users", headers=viewer).status_code == 200
    assert client.post(f"{API}/users", headers=viewer, json={
        "email": "x@example.com", "full_name": "X Y", "password": "Str0ng-password!"}).status_code == 403


def test_user_cannot_grant_themselves_roles(client, admin_headers, make_user, login, role_id, perm_id):
    mgr = make_manager(client, admin_headers, make_user, login, role_id, perm_id,
                       ["users.view", "users.manage", "roles.view"])
    me = client.get(f"{API}/auth/me", headers=mgr).json()
    res = client.patch(f"{API}/users/{me['id']}", headers=mgr, json={"role_ids": [role_id["Super Admin"]]})
    assert res.status_code == 403


def test_cannot_assign_role_with_more_permissions_than_you_hold(client, admin_headers, make_user, login, role_id, perm_id):
    mgr = make_manager(client, admin_headers, make_user, login, role_id, perm_id, ["users.view", "users.manage"])
    victim = client.post(f"{API}/users", headers=admin_headers, json={
        "email": "v@example.com", "full_name": "Victim", "password": "Str0ng-password!"}).json()
    # Doctor role has permissions the manager does not hold
    assert client.patch(f"{API}/users/{victim['id']}", headers=mgr,
                        json={"role_ids": [role_id["Doctor"]]}).status_code == 403
    assert client.post(f"{API}/users", headers=mgr, json={
        "email": "n@example.com", "full_name": "New N", "password": "Str0ng-password!",
        "role_ids": [role_id["Super Admin"]]}).status_code == 403


def test_cannot_manage_more_privileged_user(client, admin_headers, make_user, login, role_id, perm_id):
    mgr = make_manager(client, admin_headers, make_user, login, role_id, perm_id, ["users.view", "users.manage"])
    admin_id = client.get(f"{API}/auth/me", headers=admin_headers).json()["id"]
    assert client.patch(f"{API}/users/{admin_id}/status", headers=mgr, json={"is_active": False}).status_code == 403
    assert client.patch(f"{API}/users/{admin_id}", headers=mgr, json={"full_name": "Pwned Admin"}).status_code == 403


def test_cannot_deactivate_self_or_last_super_admin(client, admin_headers):
    me = client.get(f"{API}/auth/me", headers=admin_headers).json()
    res = client.patch(f"{API}/users/{me['id']}/status", headers=admin_headers, json={"is_active": False})
    assert res.status_code == 403


def test_last_super_admin_cannot_be_deactivated_by_another_admin(client, admin_headers, make_user, login, role_id):
    other = client.post(f"{API}/users", headers=admin_headers, json={
        "email": "admin2@example.com", "full_name": "Admin Two", "password": "Str0ng-password!",
        "role_ids": [role_id["Super Admin"]]}).json()
    h2 = login("admin2@example.com", "Str0ng-password!")
    first_id = client.get(f"{API}/auth/me", headers=admin_headers).json()["id"]
    assert client.patch(f"{API}/users/{first_id}/status", headers=h2, json={"is_active": False}).status_code == 200
    # admin2 is now the only active Super Admin; they cannot deactivate themselves
    assert client.patch(f"{API}/users/{other['id']}/status", headers=h2, json={"is_active": False}).status_code == 403


def test_role_changes_force_relogin(client, admin_headers, make_user, login, role_id):
    make_user("nurse@example.com", "Nurse")
    headers = login("nurse@example.com")
    uid = client.get(f"{API}/auth/me", headers=headers).json()["id"]
    client.patch(f"{API}/users/{uid}", headers=admin_headers, json={"role_ids": [role_id["Doctor"]]})
    assert client.get(f"{API}/auth/me", headers=headers).status_code == 401


def test_role_permission_assignment_by_admin(client, admin_headers, role_id, perm_id):
    res = client.put(f"{API}/roles/{role_id['Nurse']}/permissions", headers=admin_headers,
                     json={"permission_ids": [perm_id["patients.view"], perm_id["beds.view"]]})
    assert res.status_code == 200
    assert {p["code"] for p in res.json()["permissions"]} == {"patients.view", "beds.view"}


def test_super_admin_role_is_locked(client, admin_headers, role_id, perm_id):
    res = client.put(f"{API}/roles/{role_id['Super Admin']}/permissions", headers=admin_headers,
                     json={"permission_ids": [perm_id["patients.view"]]})
    assert res.status_code == 403


def test_cannot_grant_permissions_you_do_not_hold(client, admin_headers, make_user, login, role_id, perm_id):
    mgr = make_manager(client, admin_headers, make_user, login, role_id, perm_id,
                       ["roles.view", "roles.manage", "users.view"])
    res = client.post(f"{API}/roles", headers=mgr, json={"name": "Sneaky", "permission_ids": [perm_id["billing.view"]]})
    assert res.status_code == 403
    # editing a role more powerful than yourself is also blocked
    res = client.put(f"{API}/roles/{role_id['Doctor']}/permissions", headers=mgr,
                     json={"permission_ids": [perm_id["roles.view"]]})
    assert res.status_code == 403


def test_create_role_validation(client, admin_headers, perm_id):
    ok = client.post(f"{API}/roles", headers=admin_headers,
                     json={"name": "Radiologist", "permission_ids": [perm_id["patients.view"]]})
    assert ok.status_code == 201 and ok.json()["is_system"] is False
    assert client.post(f"{API}/roles", headers=admin_headers, json={"name": "radiologist"}).status_code == 409
    assert client.post(f"{API}/roles", headers=admin_headers,
                       json={"name": "Bad", "permission_ids": [99999]}).status_code == 400


def test_user_manager_can_list_roles_without_roles_permission(client, admin_headers, make_user, login, role_id, perm_id):
    mgr = make_manager(client, admin_headers, make_user, login, role_id, perm_id, ["users.view", "users.manage"])
    assert client.get(f"{API}/roles", headers=mgr).status_code == 200
    assert client.get(f"{API}/permissions", headers=mgr).status_code == 403


def test_permission_changes_are_audited(client, db, admin_headers, role_id, perm_id):
    from sqlalchemy import select
    from app.models.audit_log import AuditLog
    client.put(f"{API}/roles/{role_id['Nurse']}/permissions", headers=admin_headers,
               json={"permission_ids": [perm_id["patients.view"]]})
    entry = db.scalars(select(AuditLog).where(AuditLog.action == "role.permissions_changed")).one()
    assert entry.details["after"] == ["patients.view"]
