from datetime import datetime

from .schemas import TimelineResult


class TimelineSorter:

    @staticmethod
    def sort(
        timeline: TimelineResult,
    ) -> TimelineResult:

        events = sorted(

            timeline.events,

            key=lambda event: datetime.strptime(
                event.date,
                "%Y-%m-%d"
            )

        )

        return TimelineResult(
            events=events
        )