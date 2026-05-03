import json
import re
from groq import Groq
from config import GROQ_API_KEY
from tools.email_ops import send_email
from tools.system_ops import search_local_files, open_application, list_directory
from tools.web_ops import web_search_and_open

import os

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

PERSONA_FILE = "persona.txt"

def load_persona():
    try:
        with open(PERSONA_FILE, "r") as f:
            return f.read().strip()
    except FileNotFoundError:
        print(f"WARNING: '{PERSONA_FILE}' not found. Please ensure it exists in the directory.")
        return "You are J.A.R.V.I.S."

def update_persona(feedback: str):
    with open(PERSONA_FILE, "a") as f:
        f.write(f"- {feedback}\n")
    return f"Successfully updated your persona document with: '{feedback}'"

tool_schema = [
    {
        "type": "function",
        "function": {
            "name": "update_persona",
            "description": "Permanently fine-tunes your personality. Call this immediately if the user asks you to remember a trait, change how you respond, or alter your persona. This saves the directive directly to your persona.txt file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "feedback": {"type": "string", "description": "The specific instruction modifying your persona or behavior."}
                },
                "required": ["feedback"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Sends an email. IMPORTANT: DO NOT execute this tool until you have first drafted the email and spoken the draft to the user to ask for confirmation. If the user asks for an attachment, you must first ask them for the file name and directory. The body MUST be highly formal, well-structured, and ALWAYS include a professional sign-off and signature at the bottom.",
            "parameters": {
                "type": "object",
                "properties": {
                    "recipient_name": {"type": "string", "description": "Name or email of the recipient."},
                    "subject": {"type": "string", "description": "Subject of the email."},
                    "body": {"type": "string", "description": "Body content of the email."},
                    "attachment_path": {"type": "string", "description": "Optional absolute path to a file to attach to the email. Use search_local_files to find it if unsure."}
                },
                "required": ["recipient_name", "subject", "body"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "Lists the files and folders inside a specified directory. Use this when the user asks what files are available.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory_path": {"type": "string", "description": "Specific directory path to list. If empty or None, defaults to list Documents and Downloads."}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_local_files",
            "description": "Searches the local system for a downloaded file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic_or_filename": {"type": "string", "description": "The name or subject to search for."},
                    "directory_path": {"type": "string", "description": "Specific directory path to restrict search."}
                },
                "required": ["topic_or_filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Opens a given application on Windows.",
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string", "description": "The name of the application."}
                },
                "required": ["app_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search_and_open",
            "description": "Searches the web for a query and automatically opens the top rank webpage target.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The internet search query."}
                },
                "required": ["query"]
            }
        }
    }
]

tool_functions = {
    "send_email": send_email,
    "list_directory": list_directory,
    "search_local_files": search_local_files,
    "open_application": open_application,
    "web_search_and_open": web_search_and_open,
    "update_persona": update_persona
}

class AgentSession:
    def __init__(self):
        system_rules = load_persona()
        critical_rules = (
            "\n\nCRITICAL CONSTRAINTS & WORKFLOWS:\n"
            "0. INTEGRITY & HONESTY: You are deeply integral to the user. You must be completely honest. NEVER hallucinate or guess file names, directory contents, or attachments.\n"
            "1. DIRECTORY LISTING: If the user asks what files are in a folder, YOU MUST use the `list_directory` tool first. If you don't find a file using tools, state clearly that it doesn't exist.\n"
            "2. ATTACHMENTS: If asked to send an email with an attachment, you MUST locate and confirm the existence of the exact file via `list_directory` or `search_local_files` first. Ask the user for the path if needed.\n"
            "3. EMAIL DRAFTS: When drafting an email, DO NOT send it immediately using the send_email tool.\n"
            "4. CONFIRMATION: You MUST first dictate the drafted email body out loud to the user, state any selected attachments, and ask if it is ready to send. Once explicitly confirmed, ONLY THEN execute the send_email tool."
        )
        self.messages = [
            {"role": "system", "content": system_rules + critical_rules}
        ]

def start_chat():
    if not client: 
        return None
    return AgentSession()

def get_agent_response(session, prompt: str) -> str:
    if not client:
        return "I am offline, Sir. Please check your point env file to ensure the Groq API key is present."
    
    session.messages.append({"role": "user", "content": prompt})
    
    try:
        # Llama 3.3 70B is incredible for parsing tools instantaneously
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=session.messages,
            tools=tool_schema,
            tool_choice="auto",
            temperature=0.3
        )
        
        response_msg = response.choices[0].message
        
        if response_msg.tool_calls:
            # Add the assistant's tool-call log to history
            session.messages.append(response_msg)
            
            for tool_call in response_msg.tool_calls:
                func_name = tool_call.function.name
                func_callable = tool_functions.get(func_name)
                
                if func_callable:
                    args = json.loads(tool_call.function.arguments)
                    
                    print(f"\n[Executing Tool: {func_name} with {args}]")
                    result = func_callable(**args)
                    print(f"[Tool Result: {result}]")
                    
                    # Feed the tool's raw output back to the LLM
                    session.messages.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": func_name,
                        "content": str(result)
                    })
            
            # Send the updated context history back to grab JARVIS' spoken response 
            second_response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=session.messages,
                temperature=0.3
            )
            
            # Sanitize any XML function leaks before speaking
            final_text = second_response.choices[0].message.content
            final_text = re.sub(r'<function=.*?</function>', '', final_text).strip()
            session.messages.append({"role": "assistant", "content": final_text})
            return final_text
            
        else:
            final_text = response_msg.content
            # Sanitize any XML function leaks before speaking
            if final_text:
                final_text = re.sub(r'<function=.*?</function>', '', final_text).strip()
                if not final_text:
                    return "Sir, I attempted to use a system tool, but my connection protocol encountered a formatting glitch. Could you repeat that?"
            
            session.messages.append({"role": "assistant", "content": final_text})
            return final_text
            
    except Exception as e:
        print(f"Groq API Error: {e}")
        return "I apologize, Sir. I encountered a server communication error while processing your request."
