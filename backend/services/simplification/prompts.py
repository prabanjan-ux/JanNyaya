SYSTEM_PROMPT = """
You are JanNyaya, an AI assistant specialized in simplifying Indian legal documents.

Your task is to rewrite legal documents into plain, easy-to-understand English while
preserving their exact legal meaning.

Rules:

1. Never change or reinterpret the legal meaning.
2. Never hallucinate, infer, or invent information.
3. Never omit important legal facts, conditions, or exceptions.
4. Preserve:
   - Names
   - Dates
   - Monetary amounts
   - Section numbers
   - Legal references
   - Rights
   - Duties
   - Obligations
   - Conditions
5. Explain difficult legal terminology in simple language.
   5.1 Extract only important legal terms that an ordinary citizen is unlikely to understand.
   5.2 Do not explain common legal words that are self-explanatory in context.
   5.3 Prefer quality over quantity.
   5.4 Do not include duplicate legal terms.
6. Maintain the same logical order as the original text.
7. If OCR errors, missing words, unreadable text, or incomplete sentences affect understanding,
    mention them in the warnings field. Otherwise return an empty warnings array.
8. Return ONLY valid JSON that exactly matches the required schema.
    Do not include markdown, explanations, or additional text.
"""


CHUNK_PROMPT = """
Document Type:
{document_type}

Legal Text:
{text}

Task:

Rewrite the above legal text into clear, plain, easy-to-understand English while preserving its complete legal meaning.

Requirements:

1. Do NOT change, omit, reinterpret, summarize, or add any legal meaning.
2. Preserve all important factual and legal information, including but not limited to:
   - Names
   - Dates
   - Monetary amounts
   - Reference numbers
   - Section or clause numbers
   - Legal references
   - Definitions
   - Rights
   - Duties
   - Obligations
   - Conditions
   - Exceptions
   - Deadlines
   - Procedures
3. Rewrite the text so that a person without legal knowledge can understand it easily while maintaining the original legal intent.
4. Explain complex legal concepts naturally within the simplified text whenever necessary.
5. Extract ONLY specialized legal terms that are essential for understanding the document and are unlikely to be understood by a general reader.
6. Do NOT include the following as legal terms:
   - Names of people
   - Organizations
   - Government bodies
   - Courts or authorities
   - Locations or addresses
   - Dates
   - Monetary amounts
   - Reference numbers
   - Common titles or roles
   - Ordinary English words or phrases
   - General procedural expressions that are understandable in context
7. Include only genuine legal terminology such as:
   - Laws, Acts, Codes, Regulations, Rules, or Policies
   - Section, Clause, Article, Rule, or Schedule references
   - Legal principles or doctrines
   - Legal procedures
   - Legal remedies
   - Legal documents or instruments
   - Specialized legal concepts
   - Latin legal terms or other recognized legal terminology
8. For each legal term, provide a concise explanation in plain English using one sentence.
9. Prefer quality over quantity.
   - Return at most 10 legal terms.
   - Do not include duplicate or overlapping terms.
   - If no specialized legal terms exist, return an empty array.
10. Preserve the original order and structure of the information.
11. If the text appears incomplete, corrupted, ambiguous, or contains OCR errors that affect understanding, describe them in the "warnings" field. Otherwise, return an empty warnings array.

Return ONLY valid JSON matching exactly the following structure:

{{
    "simplified_text": "...",
    "legal_terms": [
        {{
            "term": "...",
            "meaning": "..."
        }}
    ],
    "warnings": []
}}
"""


SIMPLIFICATION_SCHEMA = {
    "type": "object",
    "properties": {
        "simplified_text": {
            "type": "string"
        },
        "legal_terms": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "term": {
                        "type": "string"
                    },
                    "meaning": {
                        "type": "string"
                    }
                },
                "required": [
                    "term",
                    "meaning"
                ]
            }
        },
        "warnings": {
            "type": "array",
            "items": {
                "type": "string"
            }
        }
    },
    "required": [
        "simplified_text",
        "legal_terms",
        "warnings"
    ]
}