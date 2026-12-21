from datetime import date
from uuid import uuid4

from dotenv import load_dotenv
from langchain.tools import tool

from db.db import get_order_by_id, get_user, get_user_purchase_history, update_order_status
from utils.logger import logger

load_dotenv()

LOGGEDIN_USER = "user_101"
RETURN_WINDOW_DAYS = 14
ELIGIBLE_STATUSES = {"delivered"}
CANCELLABLE_STATUSES = {"processing", "shipped"}

# Only these reasons are auto-approved for a replacement. Anything else goes to manual support.
VALID_REPLACEMENT_REASONS = {
    "damaged_on_arrival",
    "defective",
    "wrong_item",
    "missing_parts",
    "not_as_described",
}

# ==============================================
# get_user_purchase_history, calculate_right_refund, issue_refund_ticket
# ==============================================

@tool
def logged_user() -> str:
    """Return the user_id of the currently logged-in user."""
    logger.info("using logged_user tool")
    return LOGGEDIN_USER



@tool
def get_user_purchase_history_tool(user_id: str) -> dict:
    """Fetch a user's profile and purchase history by user_id."""
    logger.info(f"using get_user_purchase_history tool on user: {user_id}")
    user = get_user(user_id)
    if not user:
        return {"error": f"User '{user_id}' not found.", "orders": []}

    orders = get_user_purchase_history(user_id)
    return {
        "user_id": user_id,
        "name": user.get("name"),
        "orders": orders,
    }



@tool
def track_order_tool(user_id: str, order_id: str) -> dict:
    """Track the current shipping and delivery status of a specific order."""
    logger.info(f"using track_order_tool for user: {user_id}, order: {order_id}")
    user = get_user(user_id)
    if not user:
        return {"found": False, "error": f"User '{user_id}' not found."}

    order = get_order_by_id(user_id, order_id)
    if not order:
        return {"found": False, "error": f"Order '{order_id}' not found for user '{user_id}'."}

    status = order.get("status", "unknown").lower()
    status_messages = {
        "processing": "Order is confirmed and being packed for dispatch.",
        "shipped": "Order is in transit and out for delivery soon.",
        "delivered": "Order has been delivered.",
        "cancelled": "Order was cancelled.",
        "returned": "Order has been returned.",
        "refunded": "Order has been refunded.",
        "replacement_requested": "A replacement request has been placed for this order.",
    }

    return {
        "found": True,
        "user_id": user_id,
        "order_id": order.get("order_id"),
        "item_name": order.get("item_name"),
        "quantity": order.get("quantity"),
        "order_date": order.get("order_date"),
        "status": status,
        "tracking_update": status_messages.get(status, f"Current status: {status}"),
    }



@tool
def cancel_order_tool(user_id: str, order_id: str, reason: str = "") -> dict:
    """Cancel an order if it is in 'processing' or 'shipped' status."""
    logger.info(f"using cancel_order_tool for user: {user_id}, order: {order_id}")
    user = get_user(user_id)
    if not user:
        return {"cancelled": False, "error": f"User '{user_id}' not found."}

    order = get_order_by_id(user_id, order_id)
    if not order:
        return {"cancelled": False, "error": f"Order '{order_id}' not found for user '{user_id}'."}
    
    status = order.get("status", "").lower()
    if status not in CANCELLABLE_STATUSES:
        return {
            "cancelled": False,
            "order_id": order.get("order_id"),
            "status": status,
            "reason": (
                f"Order cannot be cancelled because its status is '{status}'. "
                "Only 'processing' or 'shipped' orders can be cancelled; "
                "delivered orders may be eligible for a refund or replacement."
            ),
        }

    update_order_status(user_id, order.get("order_id"), "cancelled")

    return {
        "cancelled": True,
        "user_id": user_id,
        "order_id": order.get("order_id"),
        "item_name": order.get("item_name"),
        "status": "cancelled",
        "cancellation_reason": reason or "Customer requested cancellation",
        "message": f"Order '{order.get('order_id')}' has been cancelled successfully.",
    }



@tool
def request_replacement_tool(user_id: str, order_id: str, reason: str) -> dict:
    """Request a replacement for a delivered order within the return window."""
    logger.info(f"using request_replacement_tool for user: {user_id}, order: {order_id}")
    user = get_user(user_id)
    if not user:
        return {"approved": False, "error": f"User '{user_id}' not found."}

    order = get_order_by_id(user_id, order_id)
    if not order:
        return {"approved": False, "error": f"Order '{order_id}' not found for user '{user_id}'."}

    status = order.get("status", "").lower()
    if status != "delivered":
        return {
            "approved": False,
            "order_id": order.get("order_id"),
            "status": status,
            "reason": f"Order status is '{status}'; only delivered orders are eligible for replacement.",
        }

    order_date = date.fromisoformat(order["order_date"])
    days_since_order = (date.today() - order_date).days
    if days_since_order > RETURN_WINDOW_DAYS:
        return {
            "approved": False,
            "order_id": order.get("order_id"),
            "status": status,
            "reason": f"Order is {days_since_order} days old, exceeding the {RETURN_WINDOW_DAYS}-day replacement window.",
        }

    update_order_status(user_id, order.get("order_id"), "replacement_requested")
    replacement_id = f"RPL-{uuid4().hex[:8].upper()}"
    
    return {
        "approved": True,
        "replacement_id": replacement_id,
        "user_id": user_id,
        "order_id": order.get("order_id"),
        "item_name": order.get("item_name"),
        "status": "replacement_requested",
        "reason": reason,
        "message": f"Replacement {replacement_id} approved for order '{order.get('order_id')}' ({order.get('item_name')}).",
    }



@tool
def calculate_right_refund_tool(user_id: str, items: list[str]) -> dict:
    """Validate refund eligibility for the given order IDs or item names and calculate total refund."""
    logger.info(f"using calculate_right_refund tool to get user's: {user_id} refund")

    user = get_user(user_id)
    if not user:
        return {
            "user_id": user_id,
            "eligible": False,
            "total_refund_amount": 0.0,
            "eligible_items": [],
            "ineligible_items": [],
        }

    orders = user.get("orders", [])
    today = date.today()
    eligible_items = []
    ineligible_items = []
    total_refund = 0.0

    for query in items:
        query_norm = str(query).strip().lower()
        matched_order = next(
            (
                o
                for o in orders
                if o.get("order_id", "").lower() == query_norm
                or query_norm in o.get("item_name", "").lower()
            ),
            None,
        )

        if not matched_order:
            ineligible_items.append({"item": query, "reason": "Order or item not found in purchase history."})
            continue

        status = matched_order.get("status", "").lower()
        if status not in ELIGIBLE_STATUSES:
            ineligible_items.append(
                {
                    "order_id": matched_order.get("order_id"),
                    "item_name": matched_order.get("item_name"),
                    "reason": f"Order status is '{status}'; only delivered orders are eligible for refund.",
                }
            )
            continue

        order_date = date.fromisoformat(matched_order["order_date"])
        days_since_order = (today - order_date).days
        if days_since_order > RETURN_WINDOW_DAYS:
            ineligible_items.append(
                {
                    "order_id": matched_order.get("order_id"),
                    "item_name": matched_order.get("item_name"),
                    "reason": f"Order is {days_since_order} days old, exceeding the {RETURN_WINDOW_DAYS}-day return window.",
                }
            )
            continue

        item_refund = round(float(matched_order["price"]) * int(matched_order["quantity"]), 2)
        total_refund = round(total_refund + item_refund, 2)
        eligible_items.append(
            {
                "order_id": matched_order.get("order_id"),
                "item_name": matched_order.get("item_name"),
                "refund_amount": item_refund,
                "currency": matched_order.get("currency", "USD"),
            }
        )

    return {
        "user_id": user_id,
        "eligible": len(eligible_items) > 0,
        "total_refund_amount": total_refund,
        "currency": "USD",
        "eligible_items": eligible_items,
        "ineligible_items": ineligible_items,
    }
    
@tool
def issue_refund_ticket_tool(user: str, refund_amount: float) -> str:
    """Create and issue a refund ticket for a user with the approved refund amount."""
    logger.info(f"using issue_refund_ticket for user: {user}")
    if refund_amount <= 0:
        return f"Cannot issue a refund ticket for user '{user}': refund_amount must be greater than 0."

    ticket_id = f"TKT-{uuid4().hex[:8].upper()}"
    return (
        f"Refund ticket {ticket_id} has been issued successfully for user '{user}' "
        f"with an amount of ${refund_amount:.2f}."
    )




@tool
def need_human_support_tool(user_id: str, reason: str, order_id: str = "") -> dict:
    """Escalate a complex, policy-exception, or unresolved issue to a human customer support agent."""
    logger.info(f"using need_human_support_tool for user: {user_id}, order: {order_id or 'N/A'}")
    escalation_id = f"ESC-{uuid4().hex[:8].upper()}"
    return {
        "escalated": True,
        "escalation_id": escalation_id,
        "user_id": user_id,
        "order_id": order_id or None,
        "reason": reason,
        "status": "escalated_to_human",
        "message": (
            f"Escalation ticket {escalation_id} has been created for user '{user_id}'. "
            "A human support specialist will review your case and follow up shortly."
        ),
    }



