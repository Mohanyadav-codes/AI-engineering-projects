from time import sleep
import os
from pathlib import Path
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key kaha hai ustaad")

client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"

def get_product_price(product):
    if product == 'iphone17':
        return 1000
    elif product == 'iphone15':
        return 500
    else: 
        return 0

def calculator(expression):
    try:
        return eval(expression)
    except:
        return "calc error!"

tools = {
    "get_product_price": get_product_price,
    "calculator": calculator
}

system_prompt = """
    you are a shopping assistant.

    you have these tools:
    get_product_price(product) 
    calculator(expression)
    IMPORTANT:
    call tools exactly like these examples:

    Action: get_product_price("iphone17")
    Action: calculator("5000-1000")

    Never write: 
    get_product_price(product="iphone17")

    Never write:
    calculator(expression="5000-1000")

    Follow these Rules: 

    1. Decide what you need to use next.
    2. Call only ONE tool at a time.
    3. After writing an action STOP IMMEDIATELY.
    4. Never guess or invent a tool result.
    5. Wait untill you receive an observation.
    6. Then decide you next action.
    7. When the task is complete, give the final Answer.

    FORMAT:

    Thought: what you need to do
    Action: tool_name(argument)

    when finished:
    Final Answer: your answer 
"""

def run_agent(question):
    messages = [
        {
            "role": "system",
            "content":system_prompt
        },
        {
            "role":"user",
            "content": question
        }
    ]

    for step in range(5): # range --> how many agents can be used here we have only 2.
        print("\n-----------------------")
        print("STEP", step + 1)
        print("-----------------------")

        response = client.chat.completions.create(
            model= "openai/gpt-oss-120b",
            messages= messages,
            temperature= 0
        )

        answer= response.choices[0].message.content

        print(answer)

        # agent is finished

        if "Final Answer:" in answer:
            break

        # Find the action 
        match = re.search(
            r"Action:\s*(\w+)\((.*?)\)",
            answer
        )

        if match:

            tool_name = match.group(1)
            tool_input = match.group(2)
            tool_input = tool_input.strip()
            tool_input = tool_input.strip('"')

        # run the tool
        if tool_name in tools:
            tool = tools[tool_name]
            observation = tool(tool_input)

        else:
            observation = "tool not found !"

        print(
            "Observation:",
            observation
        )

        # add llm response to memory
        messages.append({
            "role": "assistant",
            "content": answer
        })

        # Give tool result back to LLM
        messages.append({
            "role": "user",
            "content": 
                "Observation: "
                + str(observation)
        })
        sleep(5)

prompt = """
    I have 5000 rupees. what is the price of an iphone17?
    and how much money will i have left if i buy it ?
"""
run_agent(prompt)