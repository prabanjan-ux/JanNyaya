from datetime import datetime

from .schemas import (
    TimelineEvent,
    TimelineResult,
)


class TimelineValidator:

    @staticmethod
    def validate(
        timeline: TimelineResult,
    ) -> TimelineResult:

        validated = []

        seen = set()

        for event in timeline.events:

            if not event.date:
                continue

            try:
                datetime.strptime(
                    event.date,
                    "%Y-%m-%d"
                )
            except ValueError:
                continue

            key = (
                event.date,
                event.title.lower(),
                tuple(sorted(event.entities))
            )

            # Remove duplicates
            if key in seen:
                continue

            seen.add(key)

            validated.append(event)

        return TimelineResult(
            events=validated
        )