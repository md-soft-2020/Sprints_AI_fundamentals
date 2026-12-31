from collections.abc import Iterator
import httpx
import ollama


MODEL = "qwen3:1.7b"
CHAT_ERRORS = (ollama.ResponseError, httpx.RequestError, ConnectionError)

Message = dict[str, str]

def stream_chat_turn(user_message: str, history: list[Message]) -> Iterator[str]:
    """Yield reply text and save the turn only after the stream completes."""
    user_turn = {"role": "user", "content": user_message}

    stream = ollama.chat(
        model=MODEL,
        messages=[*history, user_turn],
        think=False,
        stream=True,
    )

    chunks: list[str] = []
    for chunk in stream:
        delta = chunk.message.content
        if delta:
            chunks.append(delta)
            yield delta

    # If the stream raises, execution never reaches this point.
    history.extend(
        [
            user_turn,
            {"role": "assistant", "content": "".join(chunks)},
        ]
    )


def main() -> None:
    system_name = input("Give a name to your assistant: ").strip()
    system_role = input("Give a role to your assistant: ").strip()

    print(
        f"In this conversation your assistant will be called ({system_name}) "
        f"and its role will be ({system_role}).\n"
    )

    history: list[Message] = [{"role": "system", "content": system_role}]

    while True:
        user_message = input("You: ").strip()
        if user_message == "/exit":
            break
        if not user_message:
            continue

        try:
            for delta in stream_chat_turn(user_message, history):
                print(delta, end="", flush=True)
        except CHAT_ERRORS as exc:
            print(f"\nOllama request interrupted: {exc}")
        except KeyboardInterrupt:
            print("\nReply interrupted by the user.")
        else:
            print()


if __name__ == "__main__":
    main()