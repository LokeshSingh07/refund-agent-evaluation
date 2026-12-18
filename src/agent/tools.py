from datetime import date
from uuid import uuid4

from dotenv import load_dotenv
from langchain.tools import tool

from db.db import get_order_by_id, get_user, get_user_purchase_history, update_order_status
from utils.logger import logger

load_dotenv()

LOGGEDIN_USER = "user_101"
RETURN_WINDOW_DAYS = 7
ELIGIBLE_STATUSES = {"delivered"}


# ==============================================
# get_user_purchase_history, calculate_right_refund, issue_refund_ticket
# ==============================================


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
def logged_user() -> str:
    """Return the user_id of the currently logged-in user."""
    logger.info("using logged_user tool")
    return LOGGEDIN_USER





@tool
def track_order_tool(user_id: str, order_id: str) -> dict:
    """Track the current shipping and delivery status of a specific order."""
    logger.info(f"using track_order_tool for user: {user_id}, order: {order_id}")
    




@tool
def cancel_order_tool(user_id: str, order_id: str, reason: str = "") -> dict:
    """Cancel an order if it is still in 'processing' status."""
    




@tool
def request_replacement_tool(user_id: str, order_id: str, reason: str) -> dict:
    """Request a replacement for a delivered order within the return window."""
    logger.info(f"using request_replacement_tool for user: {user_id}, order: {order_id}")
    
