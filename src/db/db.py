from .data import USERS_DB
from rich import print

def get_user(user_id: str) -> dict | None:
    """Return a user record by user_id, or None if not found."""
    return USERS_DB.get(user_id)


def get_all_users() -> list[dict]:
    """Return all user records from the local store."""
    return list(USERS_DB.values())


def get_user_purchase_history(user_id: str) -> list[dict]:
    """Return the list of orders for a given user_id."""
    user = USERS_DB.get(user_id)
    if not user:
        return []
    return user.get("orders", [])


def get_order_by_id(user_id: str, order_id: str) -> dict | None:
    """Return a specific order for a user, or None if not found."""
    for order in get_user_purchase_history(user_id):
        if order.get("order_id") == order_id:
            return order
    return None



# print(get_user("user_101"))
# print(get_all_users())
# print(get_user_purchase_history('user_101'))
# print(get_order_by_id('user_101', 'ORD-1002'))