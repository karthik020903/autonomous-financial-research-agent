import pandas as pd


def find_nearest_reporting_period(
    available_dates,
    target_date,
    tolerance_days=7
):

    target = pd.Timestamp(target_date)

    candidates = []

    for date in available_dates:

        actual = pd.Timestamp(date)

        difference = abs(
            (actual - target).days
        )

        if difference <= tolerance_days:

            candidates.append(
                (difference, actual)
            )

    if not candidates:
        return None

    candidates.sort(
        key=lambda item: item[0]
    )

    return candidates[0][1]