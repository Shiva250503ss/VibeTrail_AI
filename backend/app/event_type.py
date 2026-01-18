event_type_to_place_types: dict[str, list[str]] = {
    "Birthday Party": [
        "restaurant",       # for dining + cake
        "bar",              # for adult celebrations
        "amusement_park",   # fun activity venues
        "night_club",
        "park"
    ],
    "Children's Birthday Party": [
        "amusement_park",   # primary kid-friendly venues
        "park",             # playgrounds or picnic areas
        "playground",       # very explicit kid focus
        "restaurant",       # pizza places, family eateries
        "bowling_alley"
    ],
    "Wedding": [
        "church", 
        "place_of_worship", 
        "banquet_hall",     # large event halls
        "park",             # outdoor ceremonies
        "restaurant",       # reception-style restaurants
        "bar",
    ],
    "Party (Other)": [
        "point_of_interest",  # catch-all fallback
        "event_space",        # if supported by your Google project
        "night_club",         # for evening/club-style parties
    ],
}
