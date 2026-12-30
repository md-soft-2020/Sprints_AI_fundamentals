import ollama
from ollama import ResponseError
from httpx import ReadError


def main():
    system_name= input("Give a name to your assistant: ")
    system_role = input("Give a role to your assistant: ")
    print(f"In this conversation your assistant will be called ({system_name}) and its role will be ({system_role}) \n")
    messages = [
        {
            "role": "system",
            "content": system_role
        }
    ]
    while True:
        user_message = input("You: ")
        if user_message == "/exit":
            break

        messages.append(
            {
                "role": "user",
                "content": user_message
            }
        )
        """
        How would you handle a disconnect during streaming so the CLI tells the user the reply was interrupted and lets them keep chatting?
        Catche KeyboardInterrupt and SystemExit for ollama API error, making scripts and notebooks harder to stop.
        """
        try:
            response = ollama.chat(
                model= "qwen3:1.7b",
                messages= messages,
                think= True,
                stream= True
            )

            assistant_response = ""
            for chunk in response:
                delta = chunk.message.content
                print(delta, end="", flush= True)
                assistant_response += delta

            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_response
                }
            )
        except ResponseError:
            print("Connecting to your ollama API failed!")
            continue
        except KeyboardInterrupt:
            print("\nLLM response interrupted by the user CRTL+C!")
            continue
        except ReadError:
            print("\nReading LLM's output failed (streaming the ouput failed!)")
            del messages[-1] #Removes the last user_message if the streaming did not complete!
                           

if __name__ == "__main__":
    main()