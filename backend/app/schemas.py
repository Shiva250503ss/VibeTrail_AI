# backend/app/schemas.py
from datetime import date,time
from typing import List, Optional, Literal, Union
from pydantic import BaseModel, Field, model_validator

Borough = Literal["Manhattan", "Brooklyn", "Queens", "The Bronx", "Staten Island"]
DayPeriod = Literal["Morning", "Afternoon", "Evening", "Night"]  # NEW

class EventContext(BaseModel):
    # Only these strings are allowed:
    event_type: Literal[
        "Birthday Party",
        "Children's Birthday Party",
        "Wedding",
        "Party (Other)"
    ]
    # If event_type == Party (Other), the user must fill this:
    custom_event_type: Optional[str] = Field(
        None,
        title="Custom Event Type",
        description="Required when event_type is Party (Other)"
    )
    state: Literal["New York"]  # currently fixed to New York, can be generalized later
    city: Literal["New York City"]
    borough: Union[Borough, List[Borough]]
    event_date: date
    day_period: DayPeriod = "Afternoon"
    radius: float = Field(default=3.1,gt=0,description="Search radius in miles. Must be a positive number.")

    # Must be > 0:
    guest_count: int = Field(..., gt=0)

    @model_validator(mode="after")
    def validate_logic(self):
        # If "Other" is chosen, require the custom text
        if self.event_type == "Party (Other)" and not self.custom_event_type:
            raise ValueError(
                "custom_event_type is required when event_type is 'Party (Other)'"
            )
        return self