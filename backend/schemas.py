# Pydantic models for incoming data validation
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class EventBase(BaseModel):
    user_id: str = Field(..., description="Unique ID for the user", example="user_123")
    event_type: str = Field(..., description="Type of action (e.g., page_view, add_to_cart, abandoned_cart)", example="add_to_cart")
    item_id: Optional[str] = Field(None, description="Product ID if applicable", example="shoe_001")
    value: Optional[float] = Field(0.0, description="Price of the item or cart", example=59.99)

class EventCreate(EventBase):
    pass

class EventResponse(EventBase):
    id: int
    timestamp: datetime

class AdminApproval(BaseModel):
    approved_discount: int
    context: str

class FinalCampaign(BaseModel):
    subject: str
    body: str