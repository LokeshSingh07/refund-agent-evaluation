from pydantic import BaseModel, Field

class AgentResponse(BaseModel):
    answer: str = Field(description="Response to the user.")
    conversation_continues: bool = Field(
        default=True,
        description=(
            "True if more conversation is required. "
            "False if the refund decision is final and no further discussion is needed."
        )
    )
    needs_human_support: bool = Field(description="True if the issue requires human support.")



class TopicCheck(BaseModel):
    on_topic: bool = Field(description="True if the message is about customer support")
    reason: str = Field(description="One short sentence explaining the decision")
