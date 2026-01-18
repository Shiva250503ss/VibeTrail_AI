def map_budget_to_price (bmin: int | None, bmax: int | None) -> dict:
    """
    Approximate user dollar budget into Google Places price levels (0-4)
    Returns a dict with optional 'minprince'/'maxprice' keys to include in teh query.
    """
    if bmin is None and bmax is None:
        return {}

    def to_level(value: int) -> int:
        if value <= 1000:
            return 0
        if value <= 3000:
            return 1
        if value <= 10000:
            return 2
        return 3  # treat very large budgets as upper tier

    min_lvl = to_level(bmin or 0)
    max_lvl = to_level(bmax or bmin or 0)
    # clamp so min <= max
    if min_lvl > max_lvl:
        min_lvl, max_lvl = max_lvl, min_lvl
    return {"minprice": min_lvl, "maxprice": max_lvl} # Google Places API uses to fitler by price

