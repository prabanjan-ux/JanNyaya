from gliner import GLiNER

from services.intelligence.extractors.schemas import Entity


class EntityExtractor:

    LABELS = [
        "PERSON",
        "ORGANIZATION",
        "COURT",
        "LOCATION"
    ]

    def __init__(
        self,
        model_name: str = "urchade/gliner_medium-v2.1"
    ):
        self.model = GLiNER.from_pretrained(model_name)

    def extract(self,text: str,threshold: float = 0.5) -> list[Entity]:

        predictions = self.model.predict_entities(
            text,
            self.LABELS,
            threshold=threshold
        )

        entities = []

        for item in predictions:

            entities.append(
                Entity(
                    text=item["text"],
                    label=item["label"],
                    start=item.get("start"),
                    end=item.get("end"),
                    confidence=item.get("score")
                )
            )

        return entities
