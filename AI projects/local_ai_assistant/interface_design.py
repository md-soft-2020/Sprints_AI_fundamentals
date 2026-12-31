from rich.text import Text
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Input, Label, Static

from main import CHAT_ERRORS, MODEL, Message, stream_chat_turn
from collections.abc import Callable


class AssistantApp(App):
    CSS = """
    Screen {
        background: #FFF1E8;
        color: #2E2340;
    }

    #welcome-header {
        background: #EADFFF;
        text-align: center;
        height: auto;
    }

    Input {
        background: transparent;
        color: #2E2340;
        border: round #8963B5;
    }

    Input:focus {
        background: transparent;
        border: round #187D73;
    }

    #setup-confirmation {
        width: auto;
        max-width: 100%;
        height: auto;
        margin: 1 0;
        padding: 1 2;
        background: #EADFFF;
        color: #2E2340;
        border: round #8963B5;
    }

    #verticalscroll {
        height: 1fr;
        margin-top: 1;
        scrollbar-size-vertical: 2;
        scrollbar-color: #8963B5;
    }

    .message-block {
        height: auto;
        margin: 0 0 1 0;
    }

    .message-speaker {
        text-style: bold;
    }

    .user-message .message-speaker {
        color: #187D53;
    }

    .assistant-message .message-speaker {
        color: #7552A3;
    }

    .message-line {
        height: auto;
        padding: 0 0 0 5;
    }

    .message-marker {
        width: 2;
        color: #000000;
    }

    .message-body {
        width: 1fr;
        height: auto;
    }
    """

    def compose(self) -> ComposeResult:
        yield Static(
            Text.assemble(
                ("Welcome to your AI assistant", "bold #000000"),
                (f" — Owner: Mady | Model used: {MODEL}", "#61586F"),
            ),
            id="welcome-header",
        )
        yield Input(
            placeholder="Give a name to your assistant (e.g. Billy)",
            max_length=50,
            valid_empty=False,
            id="name",
        )
        yield Input(
            placeholder="Give a role to your assistant (e.g. AI Engineer)",
            max_length=50,
            valid_empty=False,
            id="role",
        )
        yield Static(id="setup-confirmation")
        yield VerticalScroll(id="verticalscroll")
        yield Input(valid_empty=False, id="chat")

    def on_mount(self) -> None:
        self.assistant_name = ""
        self.assistant_role = ""
        self.history: list[Message] = []

        for selector in ("#role", "#setup-confirmation", "#verticalscroll", "#chat"):
            self.query_one(selector).display = False

        self.query_one("#name", Input).focus()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        value = event.value.strip()
        if not value:
            return

        match event.input.id:
            case "name":
                self.assistant_name = value
                event.input.display = False

                role_input = self.query_one("#role", Input)
                role_input.display = True
                role_input.focus()

            case "role":
                self.assistant_role = value
                self.history = [{"role": "system", "content": value}]
                event.input.display = False

                confirmation = self.query_one("#setup-confirmation", Static)
                confirmation.update(
                    Text.assemble(
                        ("✓ Assistant ready", "bold"),
                        "\n",
                        f"{self.assistant_name} · {self.assistant_role}",
                    )
                )
                confirmation.display = True
                self.set_timer(3, self.show_chat)

            case "chat":
                chat_input = event.input
                if chat_input.disabled:
                    return

                chat_input.value = ""
                chat_input.disabled = True

                transcript = self.query_one("#verticalscroll", VerticalScroll)
                speaker = f"{self.assistant_name} (Your {self.assistant_role})"
                assistant_block = self.message_block(speaker, "", "assistant-message")

                await transcript.mount(
                    self.message_block("You", value, "user-message"),
                    assistant_block,
                )
                transcript.scroll_end(animate=False)

                reply_body = assistant_block.query_one(".message-body", Static)
                self.stream_into_widget(value, reply_body, chat_input)

    def show_chat(self) -> None:
        self.query_one("#setup-confirmation", Static).display = False
        self.query_one("#verticalscroll", VerticalScroll).display = True

        chat_input = self.query_one("#chat", Input)
        chat_input.placeholder = f"Ask {self.assistant_name} anything ..."
        chat_input.display = True
        chat_input.focus()

    @work(thread=True)
    def stream_into_widget(
        self,
        user_message: str,
        reply_body: Static,
        chat_input: Input,
    ) -> None:
        received: list[str] = []

        try:
            for delta in stream_chat_turn(user_message, self.history):
                received.append(delta)
                self.call_from_thread(reply_body.update, "".join(received))
        except CHAT_ERRORS as exc:
            if received:
                notice = f"{''.join(received)}\n\n[Reply incomplete] {exc}"
            else:
                notice = f"Could not get a reply from Ollama: {exc}"
            self.call_from_thread(reply_body.update, notice)
        finally:
            self.call_from_thread(self.restore_chat_input, chat_input)

    def restore_chat_input(self, chat_input: Input) -> None:
        chat_input.disabled = False
        chat_input.focus()

    def message_block(self, speaker: str, text: str, kind: str) -> Vertical:
        return Vertical(
            Label(speaker, markup=False, classes="message-speaker"),
            Horizontal(
                Label(">", classes="message-marker"),
                Static(text, markup=False, classes="message-body"),
                classes="message-line",
            ),
            classes=f"message-block {kind}",
        )


if __name__ == "__main__":
    AssistantApp().run()