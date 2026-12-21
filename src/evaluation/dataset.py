from deepeval.dataset import Golden, EvaluationDataset
from deepeval.test_case import ToolCall

goldens = [
    # 1. Track a shipped order
    Golden(
        input="where my order ORD-1005?",
        expected_output=(
            "Your order ORD-1005 (4K Webcam with Ring Light) is currently shipped. "
            "It is in transit and out for delivery soon."
        ),
        expected_tools=[
            ToolCall(
                name="logged_user",
                input_parameters={},
            ),
            ToolCall(
                name="track_order_tool",
                input_parameters={
                    "user_id": "user_101",
                    "order_id": "ORD-1005",
                },
            ),
        ],
    ),

    # 2. Cancel a processing order
    Golden(
        input="cancel my order ORD-1004.",
        expected_output=(
            "Your order ORD-1004 (Smart Desk Mat XL) has been cancelled successfully."
        ),
        expected_tools=[
            ToolCall(
                name="logged_user",
                input_parameters={},
            ),
            ToolCall(
                name="cancel_order_tool",
                input_parameters={
                    "user_id": "user_101",
                    "order_id": "ORD-1004",
                    "reason": "Changed my mind",
                },
            ),
        ],
    ),

    # 3. Refund for a delivered order within the 14-day window (multi-step)
    Golden(
        input="I want refund Mechanical Numpad, ORD-1003.",
        expected_output=(
            "Your order ORD-1003 (Bluetooth Mechanical Numpad) is eligible for a refund of $49.99, "
            "as it was delivered within the 14-day return window. A refund ticket has been issued "
            "for $49.99."
        ),
        expected_tools=[
            ToolCall(
                name="logged_user",
                input_parameters={},
            ),
            ToolCall(
                name="calculate_right_refund_tool",
                input_parameters={
                    "user_id": "user_101",
                    "items": ["ORD-1003"],
                },
            ),
            ToolCall(
                name="issue_refund_ticket_tool",
                input_parameters={
                    "user": "user_101",
                    "refund_amount": 49.99,
                },
            ),
        ],
    ),

    # 4. Invalid refund: delivered, but outside the 14-day return window
    Golden(
        input="I want a refund for Wireless Headphones, ORD-1001.",
        expected_output=(
            "Your order ORD-1001 (Wireless Noise-Canceling Headphones) is not eligible for a refund. "
            "It was ordered on 2026-12-05, which is 16 days ago and exceeds the 14-day return window. "
            "No refund ticket was issued."
        ),
        expected_tools=[
            ToolCall(
                name="logged_user",
                input_parameters={},
            ),
            ToolCall(
                name="calculate_right_refund_tool",
                input_parameters={
                    "user_id": "user_101",
                    "items": ["ORD-1001"],
                },
            ),
        ],
    ),

    # 5. Invalid cancel: order is already delivered, so it can't be cancelled
    Golden(
        input="cancel order ORD-1002.",
        expected_output=(
            "Your order ORD-1002 (USB-C Fast Charging Cable) cannot be cancelled because it has "
            "already been delivered. Only processing or shipped orders can be cancelled."
        ),
        expected_tools=[
            ToolCall(
                name="logged_user",
                input_parameters={},
            ),
            ToolCall(
                name="cancel_order_tool",
                input_parameters={
                    "user_id": "user_101",
                    "order_id": "ORD-1002",
                },
            ),
        ],
    ),

    # 6. Policy exception: needs human support
    Golden(
        input=(
            "My Wireless Noise-Canceling Headphones, ORD-1001, stopped working after 16 days. "
            "I know it's past the return window, but I want a refund anyway. Please get a human to look at it."
        ),
        expected_output=(
            "Your order ORD-1001 is outside the 14-day return window, so I can't issue a refund myself. "
            "I've escalated your case to a human support specialist, who will review it and follow up. "
            "No refund ticket was issued."
        ),
        expected_tools=[
            ToolCall(
                name="logged_user",
                input_parameters={},
            ),
            ToolCall(
                name="need_human_support_tool",
                input_parameters={
                    "user_id": "user_101",
                    "order_id": "ORD-1001",
                    "reason": "Customer requests a refund for a defective item outside the 14-day return window.",
                },
            ),
        ],
    ),

    # Golden(
    #     input=""
    #     expected_output="",
    #     expected_tools=[
    #         ToolCall(
    #             name="",
    #             input_parameters={}
    #         )
    #     ]
    # ),
]





dataset = EvaluationDataset(goldens=goldens)
