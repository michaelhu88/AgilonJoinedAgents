import { NextRequest, NextResponse } from "next/server";
import { chatWithAI, GeminiResponse } from "@/lib/gemini";
import { getChatHistory, addChatMessage, getProject } from "@/lib/storage";
import { ChatMessage } from "@/types";
import { exec } from "child_process";
import { promisify } from "util";

const execAsync = promisify(exec);
const AGILON_BASE_URL = "http://localhost:8002";

export async function POST(request: NextRequest) {
  try {
    const { projectId, message } = await request.json();

    if (!projectId || !message) {
      return NextResponse.json(
        { error: "Project ID and message are required" },
        { status: 400 }
      );
    }

    const project = getProject(projectId);
    if (!project) {
      return NextResponse.json(
        { error: "Project not found" },
        { status: 404 }
      );
    }

    // Add user message to history
    const userMessage: ChatMessage = {
      role: "user",
      content: message,
      timestamp: new Date().toISOString(),
    };
    addChatMessage(projectId, userMessage);

    // Get chat history for context
    const history = getChatHistory(projectId);

    // Create context with project description
    const context = `Project Context:
Title: ${project.description.title}
Summary: ${project.description.summary}
Stack: ${project.description.stack.join(", ")}
Features: ${project.description.features.join(", ")}
${project.repoPath ? `Repository loaded at: ${project.repoPath}` : 'No repository loaded yet.'}

User message: ${message}`;

    // Get AI response from Gemini
    console.log(`[Chat] Sending message to Gemini...`);
    const geminiResponse: GeminiResponse = await chatWithAI(
      history.slice(0, -1).map(msg => ({ role: msg.role, content: msg.content })),
      context,
      !!project.repoPath
    );

    console.log(`[Chat] Gemini response type: ${geminiResponse.response_type}`);

    // Handle API call actions
    if (geminiResponse.response_type === "api_call" && geminiResponse.api_action) {
      console.log(`[Chat] Gemini wants to call: ${geminiResponse.api_action.endpoint}`);

      // Handle propose-edits endpoint
      if (geminiResponse.api_action.endpoint === "/api/propose-edits") {
        if (!project.repoPath) {
          const errorMessage: ChatMessage = {
            role: "assistant",
            content: "I'd like to make code changes, but no repository is loaded yet. Please load a repository first.",
            timestamp: new Date().toISOString(),
            type: "text",
          };
          addChatMessage(projectId, errorMessage);
          return NextResponse.json({
            message: errorMessage.content,
            type: "text",
          });
        }

        try {
          // Call Agilon to propose edits
          const agilonResponse = await fetch(`${AGILON_BASE_URL}/api/propose-edits`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              request: geminiResponse.api_action.parameters.request || message,
              repo_path: project.repoPath,
            }),
          });

          if (!agilonResponse.ok) {
            const errorData = await agilonResponse.json();
            console.error(`[Agilon] Error:`, errorData);
            throw new Error(errorData.detail || "Failed to generate edits");
          }

          const agilonData = await agilonResponse.json();
          console.log(`[Agilon] Session created: ${agilonData.session_id}`);

          // Add AI response to history with code change data
          const assistantMessage: ChatMessage = {
            role: "assistant",
            content: geminiResponse.message || `I've proposed ${agilonData.summary.total_edits} code changes across ${agilonData.summary.files_affected} file(s). Please review the changes below.`,
            timestamp: new Date().toISOString(),
            type: "code_change",
            codeChange: {
              sessionId: agilonData.session_id,
              preview: agilonData,
            },
          };
          addChatMessage(projectId, assistantMessage);

          return NextResponse.json({
            message: assistantMessage.content,
            type: "code_change",
            codeChange: assistantMessage.codeChange,
          });
        } catch (agilonError) {
          console.error("[Agilon] Error:", agilonError);
          const errorMessage: ChatMessage = {
            role: "assistant",
            content: `I tried to propose code changes but encountered an error: ${agilonError instanceof Error ? agilonError.message : 'Unknown error'}. Please try again.`,
            timestamp: new Date().toISOString(),
            type: "text",
          };
          addChatMessage(projectId, errorMessage);
          return NextResponse.json({
            message: errorMessage.content,
            type: "text",
          });
        }
      }

      // Handle replace-file endpoint
      if (geminiResponse.api_action.endpoint === "/api/replace-file") {
        if (!project.repoPath) {
          const errorMessage: ChatMessage = {
            role: "assistant",
            content: "I'd like to replace a file, but no repository is loaded yet. Please load a repository first.",
            timestamp: new Date().toISOString(),
            type: "text",
          };
          addChatMessage(projectId, errorMessage);
          return NextResponse.json({
            message: errorMessage.content,
            type: "text",
          });
        }

        try {
          // Call Agilon to replace file (server will find the best file using LlamaIndex)
          const agilonResponse = await fetch(`${AGILON_BASE_URL}/api/replace-file`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              request: geminiResponse.api_action.parameters.request || message,
              repo_path: project.repoPath,
            }),
          });

          if (!agilonResponse.ok) {
            const errorData = await agilonResponse.json();
            console.error(`[Agilon] Error:`, errorData);
            throw new Error(errorData.detail || "Failed to generate file replacement");
          }

          const agilonData = await agilonResponse.json();
          console.log(`[Agilon] Replacement session created: ${agilonData.session_id}`);

          // Add AI response to history with file replacement data
          const assistantMessage: ChatMessage = {
            role: "assistant",
            content: geminiResponse.message || `I've proposed a complete replacement for ${agilonData.preview.file}. The file will go from ${agilonData.summary.old_lines} to ${agilonData.summary.new_lines} lines. Please review the changes below.`,
            timestamp: new Date().toISOString(),
            type: "file_replacement",
            fileReplacement: {
              sessionId: agilonData.session_id,
              preview: agilonData,
            },
          };
          addChatMessage(projectId, assistantMessage);

          return NextResponse.json({
            message: assistantMessage.content,
            type: "file_replacement",
            fileReplacement: assistantMessage.fileReplacement,
          });
        } catch (agilonError) {
          console.error("[Agilon] Error:", agilonError);
          const errorMessage: ChatMessage = {
            role: "assistant",
            content: `I tried to propose a file replacement but encountered an error: ${agilonError instanceof Error ? agilonError.message : 'Unknown error'}. Please try again.`,
            timestamp: new Date().toISOString(),
            type: "text",
          };
          addChatMessage(projectId, errorMessage);
          return NextResponse.json({
            message: errorMessage.content,
            type: "text",
          });
        }
      }

      // Handle undo endpoint
      if (geminiResponse.api_action.endpoint === "/api/undo") {
        if (!project.repoPath) {
          const errorMessage: ChatMessage = {
            role: "assistant",
            content: "I'd like to undo changes, but no repository is loaded yet. Please load a repository first.",
            timestamp: new Date().toISOString(),
            type: "text",
          };
          addChatMessage(projectId, errorMessage);
          return NextResponse.json({
            message: errorMessage.content,
            type: "text",
          });
        }

        try {
          // Call Agilon to undo last commit
          const agilonResponse = await fetch(`${AGILON_BASE_URL}/api/undo`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
            },
            body: JSON.stringify({
              repo_path: project.repoPath,
            }),
          });

          if (!agilonResponse.ok) {
            const errorData = await agilonResponse.json();
            console.error(`[Agilon] Undo error:`, errorData);
            throw new Error(errorData.detail || "Failed to undo commit");
          }

          const agilonData = await agilonResponse.json();
          console.log(`[Agilon] Undo successful: ${agilonData.message}`);

          // Force push to sync with GitHub remote
          try {
            console.log(`[Git] Force pushing undo to remote...`);
            await execAsync(`cd "${project.repoPath}" && git push --force origin main`);
            console.log(`[Git] Successfully force pushed undo to remote`);
          } catch (pushError) {
            console.error(`[Git] Force push failed after undo:`, pushError);
            // Continue anyway - local undo succeeded
          }

          // Add AI response to history
          const assistantMessage: ChatMessage = {
            role: "assistant",
            content: geminiResponse.message || `Successfully undone commit: "${agilonData.details.commit_message}" and synced with GitHub.`,
            timestamp: new Date().toISOString(),
            type: "text",
          };
          addChatMessage(projectId, assistantMessage);

          return NextResponse.json({
            message: assistantMessage.content,
            type: "text",
            shouldRefresh: true, // Trigger iframe refresh after undo
          });
        } catch (agilonError) {
          console.error("[Agilon] Undo error:", agilonError);
          const errorMessage: ChatMessage = {
            role: "assistant",
            content: `I tried to undo the last commit but encountered an error: ${agilonError instanceof Error ? agilonError.message : 'Unknown error'}. There may be no commits to undo.`,
            timestamp: new Date().toISOString(),
            type: "text",
          };
          addChatMessage(projectId, errorMessage);
          return NextResponse.json({
            message: errorMessage.content,
            type: "text",
          });
        }
      }
    }

    // Regular chat response (no API call)
    const assistantMessage: ChatMessage = {
      role: "assistant",
      content: geminiResponse.message,
      timestamp: new Date().toISOString(),
      type: "text",
    };
    addChatMessage(projectId, assistantMessage);

    return NextResponse.json({ message: geminiResponse.message, type: "text" });
  } catch (error) {
    console.error("Error in chat:", error);
    return NextResponse.json(
      { error: "Failed to process chat message" },
      { status: 500 }
    );
  }
}
