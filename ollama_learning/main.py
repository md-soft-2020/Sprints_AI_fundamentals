import ollama
import time


""" FIRST LLM Assistan application """

# now = time.perf_counter()
# model = "model-does-not-yet-exist"
# try:
#     response: ollama.ChatResponse = ollama.chat(
#         model= 'qwen3:1.7b',
#         messages= [
#             {
#                 'role': 'system',
#                 'content': 'You are a AI Engineer'
#             },
#             {   'role': 'user',
#                 'content': 'What ollama is for ?'
#             }
#         ]
#     )
# except ollama.ResponseError as e:
#     print("Error:", e.error)
#     if e.status_code == 404:
#         ollama.pull(model)
# end = time.perf_counter()

# latency = end - now
# info = ollama.show("qwen3:1.7b")

# info_dict = {
#     "latency": latency,
#     "model_details": info.details,
#     "model_modified_at": info.modified_at
# }

# print(info_dict)

# # print(response.message.content)


""" SECOND LLM Assistant application: LLM to remember history of the conversation """

# # Give a role to your AI
# messages = [
#     {
#         'role': 'system',
#         'content': 'You are a software developper'
#     }
# ]

# while True:
#     user_input = input("You: ")
#     if user_input.lower() == "/exit":
#         break

#     # As the user asks your question
#     messages.append(
#         {
#             'role': 'user',
#             'content': user_input
#         }   
#     )
#     response = ollama.chat(
#         model= 'qwen3:1.7b',
#         messages= messages
#     )
#     assistant_response = response.message.content

#     print("AI", assistant_response)

#     # Provides the previous answers to the user's previous prompts to LLM
#     messages.append(
#         {
#             'role': 'assistant',
#             'content': assistant_response
#         }
#     )

""" THIRD LLM Assistant application: STREAMING """

# messages = [
#     {
#         'role': 'system',
#         'content': 'You are an AI Engineer'
#     }
# ]
# while True:
#     user_input = input("You: ")
#     if user_input.lower() == '/exit':
#         break
#     messages.append(
#         {
#             'role': 'user',
#             'content': user_input
#         }
#     )
#     stream = ollama.chat(
#         model= 'qwen3:1.7b',
#         messages= messages,
#         stream= True    
#     )
#     chunks = []
#     for chunk in stream:
#         chunks.append(chunk.message.content)
#         print(
#             chunk.message.content,
#             end="",
#             flush= True,
#         )
#     print('\n')
#     assistant_response = "".join(chunks)
#     messages.append(
#         {
#             'role': 'assistant',
#             'conent': assistant_response
#         }
#     )

""" FOURTH Example: Direct HTTP requests """

# import requests
# url = "http://localhost:11434/api/chat"
# payload = {
#     "model": "qwen3:1.7b",
#     "messages": [
#         {
#         "role": "user",
#         "content": "What is ollama ?"
#         }
#     ],
#     "stream": False
# }

# response = requests.post(url, json= payload)
# result = response.json()

# print(result['message']['content'])

""" FIFTH Example: Control Model Behaviour """
response = ollama.chat(
    model= 'qwen3:1.7b',
    messages= [
        {
            'role': 'system',
            'content': 'You are a software developer'
        },
        {
            'role': 'user',
            'content': 'What is Rest API ?'
        }
    ],
    options= {
        "temperature": 0.7,
        "top_p": 0.9,
        "num_predict": 300
    },
    stream= True
)
for chunk in response:
    print(
        chunk.message.content,
        end="",
        flush= True
    )
