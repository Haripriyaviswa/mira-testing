"""Permission catalogue and default role definitions used by the seed command."""

SUPER_ADMIN = "Super Admin"
RECEPTIONIST = "Receptionist"
DOCTOR = "Doctor"
NURSE = "Nurse"
PHARMACIST = "Pharmacist"
LAB_TECHNICIAN = "Lab Technician"
ACCOUNTANT = "Accountant"
PATIENT = "Patient"

# (code, description). Codes for later modules are registered up front so roles
# can be configured before those modules are built; enforcement arrives with them.
PERMISSIONS: list[tuple[str, str]] = [
    ("patients.view", "View patient records"),
    ("patients.create", "Register patients"),
    ("patients.update", "Update patient records"),
    ("patients.delete", "Archive patient records"),
    ("doctors.view", "View doctors"),
    ("doctors.create", "Add doctors"),
    ("doctors.update", "Update doctors"),
    ("departments.view", "View departments"),
    ("departments.manage", "Manage departments"),
    ("appointments.view", "View appointments"),
    ("appointments.create", "Book appointments"),
    ("appointments.update", "Update appointments"),
    ("appointments.cancel", "Cancel appointments"),
    ("medical_records.view", "View medical records"),
    ("medical_records.create", "Create consultations and medical records"),
    ("prescriptions.view", "View prescriptions"),
    ("prescriptions.create", "Create prescriptions"),
    ("pharmacy.view", "View pharmacy inventory"),
    ("pharmacy.manage_inventory", "Manage pharmacy inventory"),
    ("pharmacy.dispense", "Dispense medicines"),
    ("laboratory.view", "View laboratory tests and reports"),
    ("laboratory.manage_tests", "Manage laboratory test catalogue and orders"),
    ("laboratory.enter_results", "Enter laboratory results"),
    ("admissions.view", "View admissions"),
    ("admissions.manage", "Admit, transfer and discharge patients"),
    ("beds.view", "View wards and beds"),
    ("beds.manage", "Manage wards and beds"),
    ("billing.view", "View invoices and payments"),
    ("billing.create", "Create invoices"),
    ("billing.record_payment", "Record payments"),
    ("staff.view", "View staff directory"),
    ("staff.manage", "Manage staff"),
    ("emergency.view", "View emergency cases"),
    ("emergency.manage", "Register and manage emergency cases"),
    ("reports.view", "View reports"),
    ("notifications.view", "View notifications"),
    ("own_records.view", "View own profile, appointments and permitted records (patient portal)"),
    ("users.view", "View user accounts"),
    ("users.manage", "Create and manage user accounts"),
    ("roles.view", "View roles and permissions"),
    ("roles.manage", "Create roles and assign permissions"),
    ("settings.manage", "Manage hospital settings"),
    ("audit_logs.view", "View audit logs"),
]

ALL_PERMISSION_CODES: list[str] = [code for code, _ in PERMISSIONS]

ROLE_DESCRIPTIONS: dict[str, str] = {
    SUPER_ADMIN: "Complete system administration",
    RECEPTIONIST: "Patient registration and appointment scheduling",
    DOCTOR: "Consultations, diagnoses, prescriptions and medical records",
    NURSE: "Patient care, vitals and nursing records",
    PHARMACIST: "Medicine inventory and prescription dispensing",
    LAB_TECHNICIAN: "Laboratory tests and results",
    ACCOUNTANT: "Billing, payments and financial reports",
    PATIENT: "Personal profile, appointments and permitted medical information",
}

DEFAULT_ROLE_PERMISSIONS: dict[str, list[str]] = {
    SUPER_ADMIN: ALL_PERMISSION_CODES,
    RECEPTIONIST: [
        "patients.view", "patients.create", "patients.update",
        "doctors.view", "departments.view",
        "appointments.view", "appointments.create", "appointments.update", "appointments.cancel",
        "emergency.view", "emergency.manage", "notifications.view",
    ],
    DOCTOR: [
        "patients.view", "doctors.view", "departments.view",
        "appointments.view", "appointments.update",
        "medical_records.view", "medical_records.create",
        "prescriptions.view", "prescriptions.create",
        "laboratory.view", "admissions.view", "emergency.view", "notifications.view",
    ],
    NURSE: [
        "patients.view", "appointments.view", "medical_records.view",
        "admissions.view", "beds.view", "emergency.view", "notifications.view",
    ],
    PHARMACIST: [
        "patients.view", "prescriptions.view",
        "pharmacy.view", "pharmacy.manage_inventory", "pharmacy.dispense",
        "notifications.view",
    ],
    LAB_TECHNICIAN: [
        "patients.view", "laboratory.view", "laboratory.manage_tests",
        "laboratory.enter_results", "notifications.view",
    ],
    ACCOUNTANT: [
        "patients.view", "billing.view", "billing.create", "billing.record_payment",
        "reports.view", "notifications.view",
    ],
    PATIENT: ["own_records.view", "notifications.view"],
}
