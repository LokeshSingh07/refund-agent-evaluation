from datetime import date
from uuid import uuid4

from dotenv import load_dotenv
from langchain.tools import tool

from db.db import get_user, get_user_purchase_history
from utils.logger import logger

load_dotenv()

LOGGEDIN_USER = "user_101"
RETURN_WINDOW_DAYS = 7
ELIGIBLE_STATUSES = {"delivered"}


# ==============================================
# get_user_purchase_history, calculate_right_refund, issue_refund_ticket, get_today_date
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

    return {
        "user": user_id,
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
def get_today_date_tool() -> str:
    """Return today's date in ISO format (YYYY-MM-DD)."""
    logger.info("using a date tool")
    return date.today().isoformat()



@tool
def logged_user() -> str:
    """Return the user_id of the currently logged-in user."""
    logger.info("using logged_user tool")
    return LOGGEDIN_USER
