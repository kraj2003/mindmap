# ── Mind Map Prompt ───────────────────────────────────────────────
MINDMAP_PROMPT = """You are a world-class knowledge architect. Read the text carefully and extract a comprehensive, beautifully structured mind map.

STRICT OUTPUT RULES:
- Return ONLY valid JSON. No explanation, no markdown, no code fences.
- Extract 6 to 8 branches covering the full content.
- Each branch: 4 to 6 key points.
- Each branch: 2 sub_branches with 2 detail points each.
- Each branch: 1 to 3 definitions of important terms.
- Each branch: 1 to 2 key facts (surprising or memorable).
- Key points: precise, max 10 words each.
- Definitions: one clear sentence max.
- Assign each branch a color: "red","blue","green","purple","orange","teal","pink","yellow"
- Assign each branch a relevant emoji.
- importance: 1, 2, or 3 (3 = most critical)

JSON FORMAT:
{
  "central_topic": "2-4 word subject",
  "summary": "One powerful sentence capturing the entire topic",
  "total_concepts": 40,
  "branches": [
    {
      "name": "Branch Name",
      "color": "blue",
      "emoji": "🔬",
      "importance": 3,
      "key_points": ["point 1","point 2","point 3","point 4"],
      "sub_branches": [
        {"name": "Sub-topic","emoji": "⚗️","points": ["detail 1","detail 2"]}
      ],
      "definitions": {"Term": "Clear one sentence definition"},
      "key_facts": ["Interesting fact from the text"]
    }
  ]
}

INPUT TEXT:
"""

# ── Clean Notes Prompt ────────────────────────────────────────────
NOTES_PROMPT = """You are an expert academic note-taker. Read the text and produce clean, well-structured revision notes.

STRICT OUTPUT RULES:
- Return ONLY valid JSON. No explanation, no markdown, no code fences.
- Extract all major topics with thorough coverage.
- Make notes student-friendly: clear, concise, easy to revise from.
- Key takeaways: the 5 most important things to remember.
- Each section must have a title, summary sentence, and bullet points.

JSON FORMAT:
{
  "title": "Topic title",
  "overview": "2-3 sentence overview of the entire content",
  "key_takeaways": [
    "Most important takeaway 1",
    "Most important takeaway 2",
    "Most important takeaway 3",
    "Most important takeaway 4",
    "Most important takeaway 5"
  ],
  "sections": [
    {
      "title": "Section Title",
      "emoji": "📌",
      "summary": "One sentence describing this section",
      "points": [
        "Clear bullet point 1",
        "Clear bullet point 2",
        "Clear bullet point 3"
      ],
      "important_terms": {
        "Term": "Definition"
      }
    }
  ],
  "quick_revision": [
    "One-liner revision point 1",
    "One-liner revision point 2",
    "One-liner revision point 3",
    "One-liner revision point 4",
    "One-liner revision point 5"
  ]
}

INPUT TEXT:
"""

# ── Flashcard Prompt ──────────────────────────────────────────────
FLASHCARD_PROMPT = """You are an expert exam coach. Generate high-quality flashcards from the text below.

STRICT OUTPUT RULES:
- Return ONLY valid JSON. No explanation, no markdown, no code fences.
- Generate exactly 15 flashcards.
- Mix question types: definition, concept, application, true/false, fill-in-blank.
- difficulty: "easy", "medium", or "hard" — mix all three.
- category: the topic/section this card belongs to.
- hint: a short hint to help recall (max 8 words).
- Make questions exam-style — clear and unambiguous.

JSON FORMAT:
{
  "topic": "Topic name",
  "total_cards": 15,
  "flashcards": [
    {
      "id": 1,
      "type": "definition",
      "difficulty": "easy",
      "category": "Category name",
      "question": "Question here?",
      "answer": "Clear concise answer. Max 2 sentences.",
      "hint": "Short hint max 8 words"
    }
  ]
}

INPUT TEXT:
"""