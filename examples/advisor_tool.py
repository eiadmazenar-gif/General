"""Advisor tool example: a cheaper executor model consults a stronger advisor model.

The executor (top-level `model`) does most of the generation; it can call the
advisor (the `model` inside the tool definition) for planning advice mid-turn.
The advisor must be at least as capable as the executor, or the API returns 400.

Requires: pip install anthropic, plus ANTHROPIC_API_KEY (or `ant auth login`).
Run:      python examples/advisor_tool.py "your question here"
"""

import sys

import anthropic

EXECUTOR_MODEL = "claude-sonnet-4-6"
ADVISOR_MODEL = "claude-opus-4-6"  # Opus 4.x advisors return readable text

ADVISOR_TOOL = {
    "type": "advisor_20260301",
    "name": "advisor",
    "model": ADVISOR_MODEL,
    "max_uses": 3,  # cap on advisor consultations per request
    # "max_tokens": 2000,                          # cap on advisor output per call
    # "caching": {"type": "ephemeral", "ttl": "5m"},  # set once; don't change mid-conversation
}


def ask(client: anthropic.Anthropic, messages: list) -> anthropic.types.beta.BetaMessage:
    return client.beta.messages.create(
        model=EXECUTOR_MODEL,
        max_tokens=16000,
        betas=["advisor-tool-2026-03-01"],
        tools=[ADVISOR_TOOL],
        messages=messages,
    )


def report(response) -> None:
    for block in response.content:
        if block.type == "text":
            print(block.text)
        elif block.type == "advisor_tool_result":
            # The block type is fixed; the content type tells you what came back.
            content = block.content
            if content.type == "advisor_result":
                print(f"\n[advisor] {content.text}\n")
            elif content.type == "advisor_redacted_result":
                # Newer advisors (Opus 5/5.5, Fable, Sonnet 5.5, ...) encrypt their advice.
                # It can't be read, only sent back on the next turn.
                print("\n[advisor] (encrypted advice)\n")
            elif content.type == "advisor_tool_result_error":
                print(f"\n[advisor error] {content.error_code}\n")

    # Advisor tokens are reported separately in usage.
    print(f"\nusage: {response.usage}")


def main() -> None:
    prompt = " ".join(sys.argv[1:]) or (
        "Plan a migration of a monolithic Flask app to three services. "
        "Consult the advisor before committing to a plan."
    )
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": prompt}]

    response = ask(client, messages)

    # The server may pause a long turn; resend to let it continue.
    while response.stop_reason == "pause_turn":
        messages.append({"role": "assistant", "content": response.content})
        response = ask(client, messages)

    report(response)

    # For a follow-up turn, append the FULL content (including advisor_tool_result
    # blocks), not just the text:
    # messages.append({"role": "assistant", "content": response.content})
    # messages.append({"role": "user", "content": "next question"})


if __name__ == "__main__":
    main()
