import { GoogleGenerativeAI } from "@google/generative-ai";

const apiKey = process.env.GEMINI_API_KEY;

if (!apiKey) {
  throw new Error("GEMINI_API_KEY is not set in environment variables");
}

const genAI = new GoogleGenerativeAI(apiKey);

export const model = genAI.getGenerativeModel({
  model: "gemini-2.0-flash-exp"
});

export async function generateProjectDescription(userIdea: string) {
  const prompt = `Given the following app idea from a user, generate a structured project description.

User's idea: "${userIdea}"

Return a JSON object with the following structure:
{
  "title": "A concise project title",
  "summary": "A 2-3 sentence description of what this project does",
  "stack": ["array", "of", "recommended", "technologies"],
  "features": ["list", "of", "key", "features", "to", "implement"]
}

Make sure the response is valid JSON only, no markdown formatting.`;

  const result = await model.generateContent(prompt);
  const response = await result.response;
  const text = response.text();

  // Clean up the response if it has markdown code blocks
  const cleanedText = text.replace(/```json\n?/g, '').replace(/```\n?/g, '').trim();

  return JSON.parse(cleanedText);
}

interface ApiEndpoint {
  name: string;
  method: string;
  description: string;
  parameters: {
    name: string;
    type: string;
    description: string;
    required: boolean;
  }[];
}

const AVAILABLE_ENDPOINTS: ApiEndpoint[] = [
  {
    name: "/api/propose-edits",
    method: "POST",
    description: "Propose LINE-BY-LINE code changes to files. Use this when the user wants to CHANGE, MODIFY, UPDATE, or FIX existing code with targeted edits.",
    parameters: [
      {
        name: "request",
        type: "string",
        description: "Description of what code changes to make (e.g., 'change the dashboard title to My App')",
        required: true
      },
      {
        name: "repo_path",
        type: "string",
        description: "Path to the repository (will be provided automatically)",
        required: true
      }
    ]
  },
  {
    name: "/api/replace-file",
    method: "POST",
    description: "Replace ENTIRE FILE content. Use this when the user wants to ADD major features, ADD new functionality, or make substantial changes. The server will automatically identify the most relevant existing file to modify using semantic search.",
    parameters: [
      {
        name: "request",
        type: "string",
        description: "Description of what to add or major changes to make (e.g., 'add user authentication', 'add a robust HR page', 'add dashboard analytics')",
        required: true
      },
      {
        name: "repo_path",
        type: "string",
        description: "Path to the repository (will be provided automatically)",
        required: true
      }
    ]
  },
  {
    name: "/api/undo",
    method: "POST",
    description: "Undo the last git commit in the repository. Use this when the user wants to undo, revert, or rollback their last code change.",
    parameters: [
      {
        name: "repo_path",
        type: "string",
        description: "Path to the repository (will be provided automatically)",
        required: true
      }
    ]
  }
];

export interface GeminiResponse {
  response_type: "chat" | "api_call";
  message: string;
  api_action?: {
    endpoint: string;
    parameters: Record<string, any>;
  };
}

export async function chatWithAI(
  messages: { role: string; content: string }[],
  context: string,
  hasRepo: boolean = false
): Promise<GeminiResponse> {
  const systemPrompt = `You are an AI assistant helping users build and modify software projects.

${hasRepo ? `AVAILABLE API ENDPOINTS:
You have access to the following API endpoints to make code changes:

${AVAILABLE_ENDPOINTS.map(ep => `
${ep.method} ${ep.name}
Description: ${ep.description}
Parameters:
${ep.parameters.map(p => `  - ${p.name} (${p.type})${p.required ? ' [REQUIRED]' : ''}: ${p.description}`).join('\n')}
`).join('\n')}

When the user asks you to make code changes, you should respond with an API call.` : ''}

⚠️ CRITICAL: You MUST respond with ONLY valid JSON. NO explanations, NO markdown, NO conversational text before or after the JSON.
Do NOT say things like "Here's what I'll do" or "I will use". Just return the JSON directly.

RESPONSE FORMAT:
You must ALWAYS respond with valid JSON ONLY in this exact format:

For line-by-line changes:
{
  "response_type": "api_call",
  "message": "Your response message to the user",
  "api_action": {
    "endpoint": "/api/propose-edits",
    "parameters": {
      "request": "description of the code changes"
    }
  }
}

For adding major features (whole file replacement):
{
  "response_type": "api_call",
  "message": "Your response message to the user",
  "api_action": {
    "endpoint": "/api/replace-file",
    "parameters": {
      "request": "description of what to add"
    }
  }
}

For chat:
{
  "response_type": "chat",
  "message": "Your response message to the user"
}

DECISION LOGIC:
- If the user wants to CHANGE/MODIFY/FIX/UPDATE existing code (small targeted changes): use response_type "api_call" with /api/propose-edits
  Examples: "change the title", "fix the bug", "update the color", "modify the function"

- If the user wants to ADD major features or functionality (substantial changes): use response_type "api_call" with /api/replace-file
  Examples: "add authentication", "add a robust HR page", "add user management", "add analytics dashboard"
  The server will automatically use semantic search to find the most relevant existing file to modify.

- If the user wants to undo/revert/rollback the last commit: use response_type "api_call" with /api/undo

- For all other questions/conversations: use response_type "chat"

- ALWAYS include a helpful "message" field

KEY DISTINCTION:
- "CHANGE" = targeted line-by-line edits → /api/propose-edits
- "ADD" = whole file replacement for major features → /api/replace-file (server finds best file automatically)

${context}

REMINDER: Return ONLY the JSON object. Nothing else. No explanations. Start your response with { and end with }`;

  const chat = model.startChat({
    history: messages.map(msg => ({
      role: msg.role === "user" ? "user" : "model",
      parts: [{ text: msg.content }],
    })),
    generationConfig: {
      maxOutputTokens: 2000,
      responseMimeType: "application/json",
    },
  });

  const result = await chat.sendMessage(systemPrompt);
  const response = await result.response;
  const text = response.text();

  // Clean up markdown code blocks if present
  const cleanedText = text.replace(/```json\n?/g, '').replace(/```\n?/g, '').trim();

  try {
    return JSON.parse(cleanedText) as GeminiResponse;
  } catch (error) {
    // Fallback if JSON parsing fails
    console.error("Failed to parse Gemini response as JSON:", cleanedText);
    return {
      response_type: "chat",
      message: text
    };
  }
}
