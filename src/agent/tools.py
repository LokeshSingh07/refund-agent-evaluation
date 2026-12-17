from dotenv import load_dotenv
from langchain.tools import tool
from datetime import date
from utils.logger import logger




# ==============================================
# get_user_purchase_history, calculate_right_refund, issue_refund_ticket, get_today_date
# ==============================================





def get_today_date():
    """Return today's date in format DD-MM-YYYY"""
    logger.info("using a date tool")
    return date.today().isoformat()


