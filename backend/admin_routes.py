
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from backend.auth import require_roles
from backend.database import (
    get_connection,
    get_user_by_id,
    list_users,
    update_user_fields,
)

router = APIRouter(prefix="/admin", tags=["Admin"])

ADMIN_ONLY = require_roles("Admin")

PROFESSIONAL_ROLES = {"lawyer", "judge", "registrar"}


class ApprovalRequest(BaseModel):
    approved: bool


class AccountStatusRequest(BaseModel):
    active: bool


def get_admin_user(user_id: int):
    user = get_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Account not found.",
        )

    return user


def reject_admin_target(user: dict):
    """Keep admin accounts protected from status and approval changes."""
    if str(user.get("role", "")).strip().casefold() == "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin accounts cannot be managed through this endpoint.",
        )


@router.get("/users")
def admin_list_users(current_user=Depends(ADMIN_ONLY)):
    """List account metadata without exposing password hashes or tokens."""
    return {"users": list_users(limit=500)}


@router.get("/pending-professionals")
def pending_professionals(current_user=Depends(ADMIN_ONLY)):
    """List verified, active professionals awaiting approval."""
    users = list_users(limit=500)

    pending = [
        user
        for user in users
        if str(user["role"]).strip().casefold() in PROFESSIONAL_ROLES
        and user["is_active"]
        and user["email_verified"]
        and not user["is_approved"]
    ]

    return {"pending": pending}


@router.patch("/users/{user_id}/approval")
def update_professional_approval(
    user_id: int,
    request: ApprovalRequest,
    current_user=Depends(ADMIN_ONLY),
):
    """Approve or revoke approval for a verified professional."""
    user = get_admin_user(user_id)
    role = str(user["role"]).strip().casefold()

    if role not in PROFESSIONAL_ROLES:
        raise HTTPException(
            status_code=400,
            detail="Only Lawyer, Judge, or Registrar accounts can be reviewed here.",
        )

    if not user["email_verified"]:
        raise HTTPException(
            status_code=400,
            detail="The user must verify their email before approval.",
        )

    update_user_fields(
        user_id,
        is_approved=int(request.approved),
        updated_at=datetime.now(timezone.utc).isoformat(),
    )

    return {
        "message": (
            "Professional account approved."
            if request.approved
            else "Professional account approval revoked."
        ),
        "user_id": user_id,
        "is_approved": request.approved,
    }


@router.patch("/users/{user_id}/status")
def update_account_status(
    user_id: int,
    request: AccountStatusRequest,
    current_user=Depends(ADMIN_ONLY),
):
    """Suspend or reactivate non-admin accounts."""
    user = get_admin_user(user_id)
    reject_admin_target(user)

    update_user_fields(
        user_id,
        is_active=int(request.active),
        updated_at=datetime.now(timezone.utc).isoformat(),
    )

    return {
        "message": (
            "Account reactivated."
            if request.active
            else "Account suspended."
        ),
        "user_id": user_id,
        "is_active": request.active,
    }


@router.delete("/users/{user_id}")
def delete_account(
    user_id: int,
    current_user=Depends(ADMIN_ONLY),
):
    """
    Delete any account except the currently authenticated admin.

    The target may have any role, including Admin. There is no last-admin
    restriction. Cases owned by the target are deleted with their handled
    linked records.
    """
    user = get_admin_user(user_id)

    current_user_id = current_user.get("id")

    # The only account-level deletion restriction.
    if (
        current_user_id is not None
        and str(current_user_id) == str(user_id)
    ):
        raise HTTPException(
            status_code=409,
            detail="You cannot delete your own currently logged-in admin account.",
        )

    with get_connection() as connection:
        # Start a transaction so a failed deletion rolls back the cleanup.
        connection.execute("BEGIN IMMEDIATE")

        # Find cases owned by the target account.
        owned_cases = connection.execute(
            "SELECT case_id FROM cases WHERE owner_user_id = ?",
            (user_id,),
        ).fetchall()

        case_ids = [row["case_id"] for row in owned_cases]

        # Delete records linked to cases owned by this account.
        for case_id in case_ids:
            connection.execute(
                "DELETE FROM judge_reviews WHERE case_id = ?",
                (case_id,),
            )
            connection.execute(
                "DELETE FROM case_assignments WHERE case_id = ?",
                (case_id,),
            )
            connection.execute(
                "DELETE FROM case_workflows WHERE case_id = ?",
                (case_id,),
            )
            connection.execute(
                "DELETE FROM cases WHERE case_id = ?",
                (case_id,),
            )

        # Remove the target user's participation in other cases.
        connection.execute(
            "DELETE FROM case_assignments WHERE lawyer_user_id = ?",
            (user_id,),
        )
        connection.execute(
            "DELETE FROM case_assignments WHERE assigned_by_user_id = ?",
            (user_id,),
        )
        connection.execute(
            "DELETE FROM judge_reviews WHERE judge_user_id = ?",
            (user_id,),
        )
        connection.execute(
            "DELETE FROM lawyer_case_types WHERE lawyer_user_id = ?",
            (user_id,),
        )

        # Find any remaining foreign-key references to the target user.
        tables = [
            row["name"]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                  AND name NOT LIKE 'sqlite_%'
                """
            ).fetchall()
        ]

        remaining_references = []

        for table in tables:
            escaped_table = table.replace('"', '""')

            foreign_keys = connection.execute(
                f'PRAGMA foreign_key_list("{escaped_table}")'
            ).fetchall()

            for fk in foreign_keys:
                if fk["table"] != "users":
                    continue

                column = fk["from"]
                escaped_column = column.replace('"', '""')

                linked = connection.execute(
                    f'SELECT 1 FROM "{escaped_table}" '
                    f'WHERE "{escaped_column}" = ? LIMIT 1',
                    (user_id,),
                ).fetchone()

                if linked:
                    remaining_references.append(
                        f"{table}.{column}"
                    )

        # Database-integrity safeguard, not a role or last-admin restriction.
        if remaining_references:
            raise HTTPException(
                status_code=409,
                detail={
                    "message": (
                        "Deletion could not finish because linked records "
                        "remain. Resolve these references before retrying."
                    ),
                    "linked_records": remaining_references,
                },
            )

        cursor = connection.execute(
            "DELETE FROM users WHERE id = ?",
            (user_id,),
        )

        if cursor.rowcount != 1:
            raise HTTPException(
                status_code=404,
                detail="Account not found.",
            )

    return {
        "message": "Account and its linked case records deleted.",
        "user_id": user_id,
        "deleted_cases": len(case_ids),
    }
