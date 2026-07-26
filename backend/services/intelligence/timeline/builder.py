from typing import List

from services.intelligence.extractors.schemas import DateInfo

from services.intelligence.relationship.schemas import RelationshipResult

from .schemas import (
    TimelineEvent,
    TimelineResult,
)


class TimelineBuilder:


    @staticmethod
    def build(
        dates: List[DateInfo],
        relationships: RelationshipResult,
    ) -> TimelineResult:

        events = []

        if not dates:
            return TimelineResult()

        sorted_dates = sorted(
            dates,
            key=lambda d: d.normalized or d.original
        )

        for date in sorted_dates:

            relationship = next(
                (
                    rel
                    for rel in relationships.relationships
                    if rel.chunk_id == date.chunk_id
                ),
                None,
            )

            title = "Legal Event"

            description = None

            entities = []

            relation = None

            if relationship:

                title = relationship.relation.replace(
                    "_",
                    " "
                ).title()

                description = relationship.evidence

                entities = [
                    relationship.source,
                    relationship.target,
                ]

                relation = relationship.relation

            events.append(

                TimelineEvent(

                    date=date.normalized
                    or date.original,

                    title=title,

                    description=description,

                    entities=entities,

                    relationship=relation,

                    chunk_id=date.chunk_id,
                )

            )

        return TimelineResult(
            events=events
        )