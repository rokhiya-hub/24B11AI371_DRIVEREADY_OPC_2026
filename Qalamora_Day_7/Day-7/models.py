"""Typed hand-off from Qalamora Sales & Support to Operations."""
from typing import Literal

from pydantic import BaseModel, Field


class CommissionRequest(BaseModel):
    customer_name: str = Field(min_length=1, max_length=80)
    product_type: Literal[
        "bookmark",
        "keychain",
        "digital",
        "frame",
        "keepsake",
        "artwork",
    ]
    quantity: int = Field(ge=1, le=100)
    requested_date: str = Field(min_length=1, max_length=80)
    personalized_text: str = Field(default="", max_length=300)
    design_notes: str = Field(default="", max_length=500)
