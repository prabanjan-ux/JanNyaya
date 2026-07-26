from services.intelligence.extractors.schemas import DateInfo
from services.intelligence.relationship.schemas import RelationshipResult

from .builder import TimelineBuilder
from .validator import TimelineValidator
from .sorter import TimelineSorter
from .schemas import TimelineResult


class TimelineEngine:

    def __init__(self):

        self.builder = TimelineBuilder()

        self.validator = TimelineValidator()

        self.sorter = TimelineSorter()

    def process(
        self,
        dates: list[DateInfo],
        relationships: RelationshipResult,
    ) -> TimelineResult:

        timeline = self.builder.build(
            dates=dates,
            relationships=relationships,
        )

        timeline = self.validator.validate(
            timeline
        )

        timeline = self.sorter.sort(
            timeline
        )

        return timeline