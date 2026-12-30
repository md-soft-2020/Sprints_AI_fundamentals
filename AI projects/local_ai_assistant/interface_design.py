from textual.app import App, ComposeResult
from textual.widgets import Header, Input, Static


#Building the header
class HeaderApp(App):

    # Layout
    CSS = """
        Screen {
            background: #FFF1E8;
            color: #2E2340;
        }

        Header {
            background: #EADFFF;
            color: #2E2340;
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
    """

    def compose(self):
        yield Header()
        yield Input(
            placeholder= "Give a name to your Assistant (e.g: Billy) ", 
            type= "text", 
            max_length= 50,
            valid_empty= False,
            id= "name"
        )
        yield Input(
            placeholder= "Give a role to your Assistant (e.g: AI Engineer)", 
            type= "text", 
            max_length= 50,
            valid_empty= False,
            id= "role"
        )
        yield Static(id= "setup-confirmation")
        yield Input(
            type= "text",
            valid_empty= False,
            id= "chat"
        )
 
    def on_mount(self):
        # Set the Header text (note the underscore in sub_title)
        self.title = "Welcome to your AI assistant"
        self.sub_title = "Owner: Mady | Model used: Qwen3:1.7b"
        
        # Query and interact with mounted widgets
        prompt_role = self.query_one("#role", Input)
        prompt_chat = self.query_one("#chat", Input)
        setup_message = self.query_one("#setup-confirmation", Static)    
        
        #Hide the widgets "role", "chat" and message
        prompt_role.display = False
        prompt_chat.display = False
        setup_message.display = True

    def on_input_submitted(self, event: Input.Submitted) -> None:
        prompt_name = self.query_one("#name", Input)  
        prompt_role = self.query_one("#role", Input)  
        prompt_chat = self.query_one("#chat", Input)
        setup_message = self.query_one("#setup-confirmation", Static)    

        if event.input.id == "name":
            self.assistant_name = event.value.strip() # saving user input
            if not self.assistant_name: # if assistance_name is empty
                return 
            prompt_role.display = True
            prompt_role.focus()
        elif event.input.id == "role":
            self.assistant_role = event.value.strip()
            if not self.assistant_role:
                return 
            prompt_name.display = False
            prompt_role.display = False

            setup_message.update(f"In this coversation your AI assistant will be called {self.assistant_name} and its role will be {self.assistant_role}")

            def hide_setup_message_display_chat():
                setup_message.display = False
                prompt_chat.placeholder = f"Ask {self.assistant_name} anything ..."
                prompt_chat.display = True
                prompt_chat.focus()  
            self.set_timer(3, callback= hide_setup_message_display_chat) #Display the setup_message for 3 secondes

if __name__ == "__main__":
    myApp = HeaderApp()
    myApp.run()

