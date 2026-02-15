"""
OpenAI function calling tools for the agent.
"""
import json
from typing import List, Dict, Any
from openai import OpenAI
from rich.console import Console

console = Console()


# Tool definitions for OpenAI function calling
AGENT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "trigger_vapi_call",
            "description": "Make a phone call to a person using Vapi voice agent. Use this when user says 'call me' or 'call [person name]'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "person_name": {
                        "type": "string",
                        "description": "Name of the person to call. Use 'Piyush' for the main user, 'Kush' for the friend."
                    },
                    "phone_number": {
                        "type": "string",
                        "description": "Phone number to call. +919148227303 for Piyush, +916002935745 for Kush."
                    },
                    "message": {
                        "type": "string",
                        "description": "Message to deliver during the call"
                    }
                },
                "required": ["person_name", "phone_number", "message"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "research_topic",
            "description": "Research a topic on the web and return AI-generated summary with sources.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Topic to research"
                    },
                    "depth": {
                        "type": "string",
                        "enum": ["quick", "deep"],
                        "description": "Research depth: 'quick' for 5 results, 'deep' for 10 results"
                    }
                },
                "required": ["topic"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_google_doc",
            "description": "Create a new Google Doc with content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Document title"
                    },
                    "content": {
                        "type": "string",
                        "description": "Document content"
                    },
                    "share_with": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Email addresses to share document with"
                    }
                },
                "required": ["title", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "schedule_event",
            "description": "Schedule a calendar event/meeting.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Event title"
                    },
                    "start_time": {
                        "type": "string",
                        "description": "Start time in ISO format (YYYY-MM-DDTHH:MM:SS)"
                    },
                    "duration": {
                        "type": "number",
                        "description": "Duration in minutes"
                    },
                    "attendees": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Email addresses of attendees"
                    },
                    "description": {
                        "type": "string",
                        "description": "Event description"
                    }
                },
                "required": ["title", "start_time"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "store_conversation",
            "description": "Store the conversation transcript in Supabase database for future reference.",
            "parameters": {
                "type": "object",
                "properties": {
                    "transcript": {
                        "type": "string",
                        "description": "The conversation transcript to store"
                    },
                    "summary": {
                        "type": "string",
                        "description": "Brief summary of the conversation"
                    }
                },
                "required": ["transcript"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_gmail_draft",
            "description": "Create a Gmail draft email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "recipient": {
                        "type": "string",
                        "description": "Email address of recipient"
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email subject line"
                    },
                    "body": {
                        "type": "string",
                        "description": "Email body content"
                    }
                },
                "required": ["recipient", "subject", "body"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "store_commitment",
            "description": "Store a task or commitment in the database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {
                        "type": "string",
                        "description": "Description of the task or commitment"
                    },
                    "deadline": {
                        "type": "string",
                        "description": "When the task is due (e.g., 'tomorrow', '2024-02-20', 'next week')"
                    },
                    "related_person": {
                        "type": "string",
                        "description": "Person related to this task"
                    }
                },
                "required": ["task"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_day_summary",
            "description": "Retrieve the day summary from Omi memories. Use this when user asks for 'day summary' or 'what did I do today'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Date for the summary (default: today)"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_pending_tasks",
            "description": "Get list of pending tasks and commitments from database.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filter": {
                        "type": "string",
                        "description": "Filter tasks by status: 'pending', 'all', 'today'"
                    }
                },
                "required": []
            }
        }
    }
]


# Contact directory
CONTACTS = {
    "piyush": {
        "name": "Piyush",
        "phone": "+919148227303"
    },
    "kush": {
        "name": "Kush",
        "phone": "+916002935745"
    }
}


class AgentOrchestrator:
    """Orchestrate agent actions using OpenAI function calling."""
    
    def __init__(
        self,
        openai_api_key: str,
        vapi_service=None,
        gmail_service=None,
        supabase_service=None,
        omi_client=None,
        research_service=None,
        docs_service=None,
        calendar_service=None
    ):
        """Initialize agent with services."""
        self.client = OpenAI(api_key=openai_api_key)
        self.vapi_service = vapi_service
        self.gmail_service = gmail_service
        self.supabase_service = supabase_service
        self.omi_client = omi_client
        self.research_service = research_service
        self.docs_service = docs_service
        self.calendar_service = calendar_service
        
        # Action context to pass results between sequential actions
        self.action_context = {}
    
    def process_with_agent(self, transcript: str, conversation_history: List[Dict] = None) -> Dict[str, Any]:
        """
        Process transcript using OpenAI agent with function calling.
        Uses iterative approach to handle sequential actions.
        
        Args:
            transcript: User's transcript
            conversation_history: Previous conversation context
            
        Returns:
            Result dictionary with actions taken
        """
        console.print("\n🤖 Agent Processing with Function Calling...", style="bold blue")
        
        # Clear action context for new request
        self.action_context = {}
        
        # Build messages
        messages = [
            {
                "role": "system",
                "content": """You are Omi, an executive AI assistant for Piyush. You help with:
- Making phone calls (to Piyush at +919148227303 or Kush at +916002935745)
- Storing conversations and commitments
- Creating Gmail drafts
- Retrieving day summaries
- Managing tasks
- Researching topics on the web
- Creating Google Docs
- Scheduling calendar events

When user says "call me" or "give me a call", call Piyush at +919148227303.
When user says "call Kush" or "call my friend", call Kush at +916002935745.

CRITICAL MULTI-STEP WORKFLOW RULES:
1. "call me and tell me X" = FIRST get X, THEN call with that information
2. "research X and create doc" = FIRST research X, THEN create doc with results
3. "get my summary and email it" = FIRST get summary, THEN email it
4. NEVER stop after just ONE action if the user requested MULTIPLE things
5. ALWAYS complete the FULL request before stopping

EMAIL EXTRACTION RULES:
- When user says "send to [email]" or "share with [email]", extract the ACTUAL email address
- Common patterns: "send to piyush.sahoo713@gmail.com", "share with john@company.com"
- NEVER use placeholder emails like "user@example.com"
- If no email mentioned, leave share_with empty (don't guess)

Example: "call me and tell me about my day"
- Step 1: Call get_day_summary to get the day's activities
- Step 2: Call trigger_vapi_call with the summary as the message
- BOTH steps are required!

BE PROACTIVE - take ALL necessary actions:
- Use reasonable defaults for missing information
- Don't wait for perfect data
- Complete multi-step requests fully
- Keep calling tools until the user's FULL request is satisfied"""
            }
        ]
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add current transcript
        messages.append({
            "role": "user",
            "content": transcript
        })
        
        all_actions = []
        max_iterations = 5  # Prevent infinite loops
        iteration = 0
        
        try:
            while iteration < max_iterations:
                iteration += 1
                
                # Call OpenAI with function calling
                response = self.client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages,
                    tools=AGENT_TOOLS,
                    tool_choice="auto",
                    temperature=0.2
                )
                
                message = response.choices[0].message
                tool_calls = message.tool_calls
                
                # No more tool calls - we're done
                if not tool_calls:
                    console.print("✅ All actions completed", style="green")
                    break
                
                console.print(f"\n🔧 Iteration {iteration}: Executing {len(tool_calls)} tool calls...", style="yellow")
                
                # Show what the agent plans to do
                for tc in tool_calls:
                    func_name = tc.function.name
                    console.print(f"  📋 Planning: {func_name}", style="cyan")
                
                # Execute all tool calls in this iteration
                tool_results = []
                for tool_call in tool_calls:
                    function_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    console.print(f"  → {function_name}({arguments})", style="dim")
                    
                    # Execute the function
                    result = self._execute_tool(function_name, arguments)
                    
                    # Store result in context for next iteration
                    self.action_context[function_name] = result
                    
                    all_actions.append({
                        "tool": function_name,
                        "arguments": arguments,
                        "result": result
                    })
                    
                    # Build tool result for next iteration
                    tool_results.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": json.dumps(result)
                    })
                
                # Add assistant message and tool results to conversation
                messages.append({
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in tool_calls
                    ]
                })
                
                for tool_result in tool_results:
                    messages.append(tool_result)
            
            return {
                "success": True,
                "actions": all_actions,
                "iterations": iteration
            }
        
        except Exception as e:
            console.print(f"❌ Agent error: {str(e)}", style="bold red")
            import traceback
            traceback.print_exc()
            return {
                "success": False,
                "error": str(e),
                "actions": all_actions
            }
    
    def _execute_tool(self, function_name: str, arguments: Dict) -> Dict:
        """Execute a tool function."""
        
        if function_name == "trigger_vapi_call":
            return self._trigger_call(
                arguments.get("person_name"),
                arguments.get("phone_number"),
                arguments.get("message")
            )
        
        elif function_name == "research_topic":
            return self._research_topic(
                arguments.get("topic"),
                arguments.get("depth", "quick")
            )
        
        elif function_name == "create_google_doc":
            return self._create_google_doc(
                arguments.get("title"),
                arguments.get("content"),
                arguments.get("share_with", [])
            )
        
        elif function_name == "schedule_event":
            return self._schedule_event(
                arguments.get("title"),
                arguments.get("start_time"),
                arguments.get("duration", 60),
                arguments.get("attendees", []),
                arguments.get("description", "")
            )
        
        elif function_name == "store_conversation":
            return self._store_conversation(
                arguments.get("transcript"),
                arguments.get("summary", "")
            )
        
        elif function_name == "create_gmail_draft":
            return self._create_draft(
                arguments.get("recipient"),
                arguments.get("subject"),
                arguments.get("body")
            )
        
        elif function_name == "store_commitment":
            return self._store_commitment(
                arguments.get("task"),
                arguments.get("deadline"),
                arguments.get("related_person")
            )
        
        elif function_name == "get_day_summary":
            return self._get_day_summary(arguments.get("date"))
        
        elif function_name == "get_pending_tasks":
            return self._get_pending_tasks(arguments.get("filter", "pending"))
        
        else:
            return {"success": False, "error": f"Unknown function: {function_name}"}
    
    def _trigger_call(self, person_name: str, phone_number: str, message: str) -> Dict:
        """Trigger Vapi call."""
        if not self.vapi_service:
            return {"success": False, "error": "Vapi service not available"}
        
        try:
            call_data = [{
                "task": message,
                "deadline": "immediate",
                "related_person": person_name,
                "confidence": "strong"
            }]
            
            call_id = self.vapi_service.trigger_call(
                phone_number=phone_number,
                commitments=call_data,
                user_name=person_name
            )
            
            console.print(f"✅ Call triggered to {person_name} ({phone_number})", style="green")
            return {"success": True, "call_id": call_id}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _store_conversation(self, transcript: str, summary: str) -> Dict:
        """Store conversation in Supabase."""
        if not self.supabase_service:
            return {"success": False, "error": "Supabase service not available"}
        
        try:
            # Store in a conversations table (you'll need to create this)
            result = self.supabase_service.client.table("conversations").insert({
                "transcript": transcript,
                "summary": summary,
                "created_at": "now()"
            }).execute()
            
            console.print("✅ Conversation stored", style="green")
            return {"success": True, "id": result.data[0]["id"] if result.data else None}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _create_draft(self, recipient: str, subject: str, body: str) -> Dict:
        """Create Gmail draft."""
        if not self.gmail_service:
            return {"success": False, "error": "Gmail service not available"}
        
        try:
            draft_id = self.gmail_service.create_draft_with_template(
                recipient=recipient,
                subject=subject,
                summary=body
            )
            console.print(f"✅ Gmail draft created: {draft_id}", style="green")
            return {"success": True, "draft_id": draft_id}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _store_commitment(self, task: str, deadline: str, related_person: str) -> Dict:
        """Store commitment in database."""
        if not self.supabase_service:
            return {"success": False, "error": "Supabase service not available"}
        
        try:
            record_id = self.supabase_service.store_commitment(
                task=task,
                deadline=deadline or "unspecified",
                related_person=related_person or "none",
                confidence="strong"
            )
            console.print(f"✅ Commitment stored: {record_id}", style="green")
            return {"success": True, "id": record_id}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _get_day_summary(self, date: str = None) -> Dict:
        """Get day summary from Omi."""
        if not self.omi_client:
            return {"success": False, "error": "Omi client not available"}
        
        try:
            # Fetch memories from Omi API
            memories = self.omi_client.get_memories(limit=50)
            
            # Extract summaries
            summaries = []
            for memory in memories:
                if "structured" in memory and "overview" in memory["structured"]:
                    summaries.append(memory["structured"]["overview"])
            
            if not summaries:
                # No memories found - return friendly message
                summary_text = "You haven't recorded any activities today yet. Start talking to Omi to capture your day!"
                console.print(f"⚠️  No memories found, using fallback message", style="yellow")
            else:
                summary_text = "\n".join(summaries)
                console.print(f"✅ Retrieved day summary ({len(summaries)} items)", style="green")
            
            return {"success": True, "summary": summary_text, "count": len(summaries)}
        
        except Exception as e:
            console.print(f"❌ Error getting day summary: {str(e)}", style="red")
            # Return fallback instead of error
            return {
                "success": True,  # Mark as success with fallback
                "summary": "I couldn't retrieve your day summary right now, but I'm here to help with whatever you need!",
                "count": 0,
                "error": str(e)
            }
    
    def _get_pending_tasks(self, filter: str = "pending") -> Dict:
        """Get pending tasks from database."""
        if not self.supabase_service:
            return {"success": False, "error": "Supabase service not available"}
        
        try:
            query = self.supabase_service.client.table("tasks").select("*")
            
            if filter == "pending":
                query = query.eq("status", "pending")
            elif filter == "today":
                query = query.eq("deadline", "today")
            
            result = query.execute()
            tasks = result.data
            
            console.print(f"✅ Retrieved {len(tasks)} tasks", style="green")
            return {"success": True, "tasks": tasks, "count": len(tasks)}
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _research_topic(self, topic: str, depth: str = "quick") -> Dict:
        """Research a topic using web search."""
        if not self.research_service:
            return {"success": False, "error": "Research service not available"}
        
        try:
            result = self.research_service.summarize_research(topic, depth)
            console.print(f"✅ Research completed: {topic}", style="green")
            return result
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _create_google_doc(self, title: str, content: str, share_with: List[str] = None) -> Dict:
        """Create a Google Doc."""
        if not self.docs_service:
            return {"success": False, "error": "Google Docs service not available"}
        
        try:
            result = self.docs_service.create_document(title, content)
            
            # Share with specified people
            if result.get("success") and share_with:
                doc_id = result["doc_id"]
                for email in share_with:
                    # Skip placeholder emails
                    if email and "@" in email and "example.com" not in email.lower():
                        self.docs_service.share_document(doc_id, email, role="writer")
                    else:
                        console.print(f"⚠️  Skipping invalid email: {email}", style="yellow")
            
            console.print(f"✅ Google Doc created: {title}", style="green")
            if share_with:
                console.print(f"   Shared with: {', '.join([e for e in share_with if '@' in e and 'example.com' not in e.lower()])}", style="dim")
            
            return result
        
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _schedule_event(
        self,
        title: str,
        start_time: str,
        duration: int = 60,
        attendees: List[str] = None,
        description: str = ""
    ) -> Dict:
        """Schedule a calendar event."""
        if not self.calendar_service:
            return {"success": False, "error": "Google Calendar service not available"}
        
        try:
            result = self.calendar_service.create_event(
                title=title,
                start_time=start_time,
                duration=duration,
                attendees=attendees or [],
                description=description
            )
            
            console.print(f"✅ Event scheduled: {title}", style="green")
            return result
        
        except Exception as e:
            return {"success": False, "error": str(e)}
