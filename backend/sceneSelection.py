from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI()

EVENT_SCENES = {
    "Wedding": [
        "Ceremony",
        "Cocktail hour",
        "Reception",
        "First Dance",
        "Arrival",
        "Departure",
    ],
    "Birthday Party": [
        "Arrival",
        "Gift Opening",
        "Dancing",
        "Cocktail hour",
        "Eating",
    ],
    "Birthday Party Child": [
        "Arrival",
        "Gift Opening",
        "Dancing",
        "Children's Party Games",
        "Eating",
    ],
    "Party (Other)": [
        "Ceremony",
        "Cocktail hour",
        "Reception",
        "First Dance",
        "Arrival",
        "Departure",
        "Gift Opening",
        "Dancing",
        "Children's Party Games",
        "Eating",
    ],
}


class SceneSelection(BaseModel):
    event_type: str
    selected_scenes: List[str]


@app.get("/scenes/{event_type}")
def get_scene_options(event_type: str):
    event_type_clean = event_type.strip().lower()
    if event_type_clean not in EVENT_SCENES:
        raise HTTPException(status_code=404, detail="Event type not found")
    
    return {
        "event_type": event_type_clean,
        "message": "You will generate 3 scenes for your event.",
        "available_scenes": EVENT_SCENES[event_type_clean],
        "max_scene_selection": 3
    }


@app.post("/scenes/select")
def select_scenes(selection: SceneSelection):
    event_type = selection.event_type.strip().lower()
    scenes = selection.selected_scenes

    # Validate event type
    if event_type not in EVENT_SCENES:
        raise HTTPException(status_code=404, detail="Event type not found")

    # Validate scene count
    if len(scenes) != 3:
        raise HTTPException(status_code=400, detail="You must select exactly 3 scenes.")

    # Validate scenes are allowed for the event type
    valid_scenes = EVENT_SCENES[event_type]
    invalid_choices = [scene for scene in scenes if scene not in valid_scenes]
    if invalid_choices:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid scene(s) for {event_type}: {invalid_choices}"
        )

    return {
        "event_type": event_type,
        "selected_scenes": scenes,
        "status": "success",
        "message": "Scenes successfully selected."
    }
