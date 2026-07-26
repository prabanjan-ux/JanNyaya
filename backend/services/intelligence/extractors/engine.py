from services.intelligence.extractors.case_number_extractor import CaseNumberExtractor
from services.intelligence.extractors.citation_extractor import CitationExtractor
from services.intelligence.extractors.date_extractor import DateExtractor
from services.intelligence.extractors.entity_extractor import EntityExtractor
from services.intelligence.extractors.money_extractor import MoneyExtractor

from services.intelligence.extractors.merger import IntelligenceMerger
from services.intelligence.extractors.schemas import (
    ChunkIntelligence,
)

class IntelligenceEngine:

    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.citation_extractor = CitationExtractor()
        self.date_extractor = DateExtractor()
        self.money_extractor = MoneyExtractor()
        self.case_number_extractor = CaseNumberExtractor()
        self.merger = IntelligenceMerger()

    def process(self,chunks):
        chunk_results = []

        for chunk in chunks:
            text=chunk["text"]
            chunk_result=ChunkIntelligence(
                chunk_id=chunk["chunk_id"],
                entities=self.entity_extractor.extract(text),
                citations=self.citation_extractor.extract(text),
                dates=self.date_extractor.extract(text),
                money=self.money_extractor.extract(text),
                case_numbers=self.case_number_extractor.extract(text),
            )
            chunk_results.append(chunk_result)

        return self.merger.merge(chunk_results)

