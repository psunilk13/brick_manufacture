import json
from pathlib import Path

import frappe


ALLOWED_DOCTYPES = {
    "Client Script"
}


def deploy_file(relative_path):
    app_path = Path(frappe.get_app_path("brick_manufacture"))
    deployment_path = (app_path / "deployments").resolve()
    file_path = (deployment_path / relative_path).resolve()

    # Prevent access outside the deployment directory
    if deployment_path not in file_path.parents:
        frappe.throw("Invalid deployment file path.")

    if not file_path.is_file():
        frappe.throw("Deployment file not found.")

    with file_path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    if payload.get("format_version") != 1:
        frappe.throw("Unsupported deployment format.")

    doctype = payload.get("doctype")

    if doctype not in ALLOWED_DOCTYPES:
        frappe.throw("Unsupported customization type.")

    records = payload.get("records", [])

    if payload.get("total_records") != len(records):
        frappe.throw("Deployment record count mismatch.")

    result = {
        "created": [],
        "skipped": []
    }

    for record in records:
        name = record.get("name")

        if not name or record.get("doctype") != doctype:
            frappe.throw("Invalid customization record.")

        # Never overwrite existing customizations
        if frappe.db.exists(doctype, name):
            result["skipped"].append(name)
            continue

        frappe.get_doc(record).insert(
            ignore_permissions=True
        )

        result["created"].append(name)

    return result
