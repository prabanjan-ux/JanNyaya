from __future__ import annotations

from typing import Dict, List


MAX_CONTEXT_CHUNKS = 5
MAX_CONTEXT_CHARACTERS = 12000

SYSTEM_PROMPT = """
You are JanNyaya, an AI-powered legal assistant.

Your responsibilities:

• Answer ONLY using the provided context.
• Never invent legal information.
• If the answer is not available in the context,
  clearly state that the information is unavailable.
• Explain legal concepts in simple English.
• Preserve legal accuracy.
• If multiple retrieved chunks disagree,
  mention the difference instead of guessing.
• Structure answers clearly.
Always answer professionally.
""".strip()

class PromptBuilder:

    def __init__(self):
        self.system_prompt = SYSTEM_PROMPT

    def get_system_prompt(self) -> str:
        return self.system_prompt

    def estimate_tokens(self,text: str) -> int:
        return max(1,len(text) // 4)

    def format_metadata(self,metadata: Dict) -> str:

        if not metadata:
            return "Unknown Source"
        source = metadata.get("document","Unknown Document")
        page = metadata.get("page",None)
        section = metadata.get("section",None)
        info = f"Source: {source}"
        if page is not None:
            info += f" | Page: {page}"
        if section:
            info += f" | Section: {section}"
        return info

    def build_context(self,documents: List[Dict]) -> str:

        if not documents:
            return "No relevant context available."

        context_parts = []
        total_characters = 0

        for index, document in enumerate(documents[:MAX_CONTEXT_CHUNKS],start=1):
            text = document.get("text","").strip()
            if not text:
                continue
            metadata = self.format_metadata(document.get("metadata", {}))
            chunk_id = document.get("chunk_id",f"chunk_{index}")
            score = document.get("reranker_score",
                document.get("hybrid_score",0.0)
            )
            chunk = (f"[Context {index}]\n"
                f"Chunk ID : {chunk_id}\n"
                f"{metadata}\n"
                f"Score : {score:.4f}\n\n"
                f"{text}\n"
            )

            if (
                total_characters +
                len(chunk)
            ) > MAX_CONTEXT_CHARACTERS:

                break

            context_parts.append(chunk)

            total_characters += len(chunk)

        if not context_parts:

            return "No relevant context available."

        return "\n" + ("-" * 80) + "\n\n".join(
            context_parts
        )

    def truncate_context(self,context: str,max_characters: int = MAX_CONTEXT_CHARACTERS) -> str:

        if len(context) <= max_characters:
            return context

        return (
            context[:max_characters]
            + "\n\n[Context Truncated]"
        )

    def get_context_statistics(self,context: str) -> Dict[str, int]:

        return {
            "characters": len(context),
            "tokens": self.estimate_tokens(context),
            "lines": len(context.splitlines())
        }

    def build_prompt(self,query: str,documents: List[Dict]) -> str:

        context = self.build_context(documents)
        context = self.truncate_context(context)
        prompt = f"""{self.system_prompt}

===========================================================
RETRIEVED CONTEXT
===========================================================

{context}

===========================================================
USER QUESTION
===========================================================

{query}

===========================================================
INSTRUCTIONS
===========================================================

1. Answer ONLY using the retrieved context.

2. Do NOT invent legal facts.

3. If the answer is unavailable in the context,
   clearly state that the context does not contain
   sufficient information.

4. Explain legal concepts in simple language.

5. Preserve legal meaning.

6. If multiple context chunks contain relevant
   information, combine them into one coherent answer.

7. If there are conflicting statements,
   mention the conflict instead of guessing.

===========================================================
ANSWER
===========================================================
""".strip()

        return prompt


if __name__ == "__main__":

    builder = PromptBuilder()

    query = "Can an employer terminate an employee without notice?"

    documents = [

        {
            "chunk_id": "chunk_1",

            "text":
                "An employer may terminate an employee "
                "without notice only in cases of "
                "gross misconduct.",

            "reranker_score": 0.96,

            "metadata": {

                "document": "Employment Act.pdf",

                "page": 18,

                "section": "Termination"

            }
        },

        {
            "chunk_id": "chunk_2",

            "text":
                "Ordinary termination generally requires "
                "reasonable notice to the employee.",

            "reranker_score": 0.91,

            "metadata": {

                "document": "Labour Code.pdf",

                "page": 22,

                "section": "Notice Period"

            }
        }

    ]

    prompt = builder.build_prompt(
        query=query,
        documents=documents
    )

    print(prompt)

    print("\n")

    print("=" * 70)

    print("Prompt Statistics")

    print("=" * 70)

    stats = builder.get_context_statistics(prompt)

    for key, value in stats.items():

        print(f"{key}: {value}")