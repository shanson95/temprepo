from datetime import datetime

DATE_FMT = "%Y-%m-%d"


def validate_create_trip_form(
    data: dict[str, str],
):
    """Validate data that is submitted to create a new trip

    Args:
      data (dict[str, str]): The form data submitted by the user represented as a dict.
    Returns:
      A mutually-exclusive tuple. The first element is the data, in valid form and able to be passed to TripService. The second element is the first error found by the validator, to be shown to the user.
    """
    if "name" not in data or data["name"].strip() == "":
        return None, "Please enter a name"

    if "distance" not in data or data["distance"].strip() == "":
        return None, "Please enter a distance"
    else:
        try:
            dist = int(data["distance"])

            if dist < 0:
                raise ValueError()
        except Exception:
            return None, "Please enter a valid distance"

    if "beginning_date" not in data or data["beginning_date"].strip() == "":
        return None, "Please enter a beginning date"
    else:
        try:
            datetime.strptime(data["beginning_date"], "%Y-%m-%d")
        except Exception:
            return None, "Please enter a valid beginning date"

    if "ending_date" not in data or data["ending_date"].strip() == "":
        return None, "Please enter a ending date"
    else:
        try:
            datetime.strptime(data["ending_date"], "%Y-%m-%d")
        except Exception:
            return None, "Please enter a valid ending date"

    beginning_date = datetime.strptime(data["beginning_date"], "%Y-%m-%d")
    ending_date = datetime.strptime(data["ending_date"], "%Y-%m-%d")

    if beginning_date > ending_date:
        return None, "Ending date must be after beginning date"

    return {
        "name": data["name"],
        "distance": int(data["distance"]),
        "beginning_date": beginning_date,
        "ending_date": ending_date,
    }, None
