#!/usr/bin/env python3
"""
Interactive terminal prompt to confirm or rename suggested event names per trip.
"""

from __future__ import annotations


def _suggest_event(trip: dict) -> str | None:
    if trip["is_home"] or trip["country"] is None:
        return None
    month = trip["start_date"].strftime("%B")
    return f"{trip['country']} {month}"


def confirm_trips(trips: list[dict]) -> list[dict]:
    abroad = [t for t in trips if not t["is_home"] and t["country"] is not None]

    if not abroad:
        print("No trips detected outside home country. All files will be organized by date only.")
        return trips

    print(f"\nDetected {len(abroad)} trip(s) outside home country:\n")

    for i, trip in enumerate(abroad, 1):
        suggestion = _suggest_event(trip)
        start = trip["start_date"].strftime("%Y-%m-%d")
        end = trip["end_date"].strftime("%Y-%m-%d")
        count = len(trip["files"])

        print(f"  Trip {i}: {trip['country']}  |  {start} → {end}  |  {count} file(s)")
        print(f"  Suggested name: \"{suggestion}\"")
        answer = input(f"  Accept, or type a new name (Enter to accept, '-' for no event name): ").strip()

        if answer == "-":
            trip["event"] = None
        elif answer == "":
            trip["event"] = suggestion
        else:
            trip["event"] = answer

        print()

    return trips
