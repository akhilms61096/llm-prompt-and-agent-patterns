"""
Reflection (maker-checker) pattern: Maker writes a draft, Checker critiques it,
Maker revises based on the critique. Repeats for N rounds.

Raises output quality significantly for tasks where correctness matters —
code review, security analysis, legal text, technical documentation.
"""

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

MAKER_PROMPT = (
    "You are a senior software engineer writing a code review. "
    "Review the provided code diff and produce a clear, actionable review comment. "
    "Cover: correctness, security, performance, and readability. "
    "If this is a revised version, incorporate all previous feedback."
)

CHECKER_PROMPT = (
    "You are a staff engineer reviewing a code review comment. "
    "Identify anything the reviewer missed, any inaccuracies, or areas where the feedback "
    "could be clearer or more specific. If the review is complete and thorough, say 'APPROVED'. "
    "Otherwise, list specific improvements needed."
)


def call_llm(system_prompt: str, user_input: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content


def run_reflection(task: str, rounds: int = 2) -> str:
    """Run maker-checker reflection for the given number of rounds."""
    draft = call_llm(MAKER_PROMPT, task)
    print(f"[Round 0 — Initial Draft]\n{draft}\n")

    for i in range(rounds):
        critique = call_llm(CHECKER_PROMPT, f"Code diff:\n{task}\n\nReview draft:\n{draft}")
        print(f"[Round {i + 1} — Critique]\n{critique}\n")

        if "APPROVED" in critique.upper():
            print("Checker approved — stopping early.")
            break

        revised_input = f"Code diff:\n{task}\n\nPrevious draft:\n{draft}\n\nChecker feedback:\n{critique}"
        draft = call_llm(MAKER_PROMPT, revised_input)
        print(f"[Round {i + 1} — Revised Draft]\n{draft}\n")

    return draft


if __name__ == "__main__":
    code_diff = """
    diff --git a/src/UserController.java b/src/UserController.java
    @@ -45,6 +45,12 @@
     @PostMapping("/users/search")
    -public List<User> searchUsers(@RequestParam String query) {
    -    return userRepository.findByName(query);
    +public List<User> searchUsers(@RequestParam String query) {
    +    String sql = "SELECT * FROM users WHERE name LIKE '%" + query + "%'";
    +    return jdbcTemplate.query(sql, new UserRowMapper());
     }
    """

    print("Running reflection pattern on a code review task...\n")
    final_review = run_reflection(code_diff, rounds=2)
    print("=" * 60)
    print("FINAL REVIEW:")
    print(final_review)
