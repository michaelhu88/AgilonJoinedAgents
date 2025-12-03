"use client";

import { useState, useRef, useEffect } from "react";
import { ChatMessage } from "@/types";
import CodeDiffViewer from "./CodeDiffViewer";

interface ChatInterfaceProps {
  projectId: string;
  initialMessages: ChatMessage[];
  onCodeApplied?: () => void;
}

export default function ChatInterface({ projectId, initialMessages, onCodeApplied }: ChatInterfaceProps) {
  const [messages, setMessages] = useState<ChatMessage[]>(initialMessages);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [applyingChanges, setApplyingChanges] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage: ChatMessage = {
      role: "user",
      content: input,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          projectId,
          message: input,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to send message");
      }

      const data = await response.json();

      const assistantMessage: ChatMessage = {
        role: "assistant",
        content: data.message,
        timestamp: new Date().toISOString(),
        type: data.type,
        codeChange: data.codeChange,
        fileReplacement: data.fileReplacement,
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Trigger iframe refresh if requested (e.g., after undo)
      if (data.shouldRefresh && onCodeApplied) {
        onCodeApplied();
      }
    } catch (error) {
      console.error("Error sending message:", error);
      // Add error message
      const errorMessage: ChatMessage = {
        role: "assistant",
        content: "Sorry, I encountered an error. Please try again.",
        timestamp: new Date().toISOString(),
        type: "text",
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleApproveChanges = async (sessionId: string, messageIndex: number, type?: string) => {
    setApplyingChanges(sessionId);

    try {
      const response = await fetch("/api/agilon/apply", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          projectId,
          sessionId,
          commitMessage: messages[messageIndex - 1]?.content || (type === "replacement" ? "AI file replacement" : "AI code edit"),
          type,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || "Failed to apply changes");
      }

      const data = await response.json();

      // Add success message
      const successMessage: ChatMessage = {
        role: "assistant",
        content: data.pushed
          ? `✅ ${data.message}`
          : `✅ ${data.message} (Note: ${data.pushError || "push failed"})`,
        timestamp: new Date().toISOString(),
        type: "text",
      };
      setMessages(prev => [...prev, successMessage]);

      // Notify parent to refresh sandbox
      if (onCodeApplied) {
        onCodeApplied();
      }
    } catch (error) {
      console.error("Error applying changes:", error);
      const errorMessage: ChatMessage = {
        role: "assistant",
        content: `❌ Failed to apply changes: ${error instanceof Error ? error.message : "Unknown error"}`,
        timestamp: new Date().toISOString(),
        type: "text",
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setApplyingChanges(null);
    }
  };

  const handleRejectChanges = (messageIndex: number) => {
    const rejectMessage: ChatMessage = {
      role: "assistant",
      content: "Changes rejected. Feel free to request different modifications.",
      timestamp: new Date().toISOString(),
      type: "text",
    };
    setMessages(prev => [...prev, rejectMessage]);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-800">
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center text-gray-500 dark:text-gray-400 mt-8">
            <p className="text-lg mb-2">Start chatting with AI</p>
            <p className="text-sm">Ask questions about your project or request features to implement</p>
          </div>
        ) : (
          messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`${msg.role === "user" ? "max-w-[80%]" : "max-w-[95%]"} rounded-lg ${
                  msg.role === "user"
                    ? "bg-indigo-600 text-white p-3"
                    : msg.type === "code_change" || msg.type === "file_replacement"
                    ? "w-full"
                    : "bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white p-3"
                }`}
              >
                {msg.role === "assistant" && msg.type === "code_change" && msg.codeChange ? (
                  <div className="space-y-3">
                    <div className="bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white p-3 rounded-lg">
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                      <p className="text-xs opacity-70 mt-1">
                        {new Date(msg.timestamp).toLocaleTimeString()}
                      </p>
                    </div>

                    <CodeDiffViewer preview={msg.codeChange.preview} />

                    <div className="flex gap-2 justify-end">
                      <button
                        onClick={() => handleRejectChanges(idx)}
                        disabled={applyingChanges !== null}
                        className="px-4 py-2 bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-900 dark:text-white rounded-lg transition-colors disabled:opacity-50"
                      >
                        Reject
                      </button>
                      <button
                        onClick={() => handleApproveChanges(msg.codeChange!.sessionId, idx)}
                        disabled={applyingChanges !== null}
                        className="px-4 py-2 bg-green-600 hover:bg-green-700 disabled:bg-green-400 text-white rounded-lg transition-colors"
                      >
                        {applyingChanges === msg.codeChange.sessionId ? "Applying..." : "Approve & Apply Changes"}
                      </button>
                    </div>
                  </div>
                ) : msg.role === "assistant" && msg.type === "file_replacement" && msg.fileReplacement ? (
                  <div className="space-y-3">
                    <div className="bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-white p-3 rounded-lg">
                      <p className="whitespace-pre-wrap">{msg.content}</p>
                      <p className="text-xs opacity-70 mt-1">
                        {new Date(msg.timestamp).toLocaleTimeString()}
                      </p>
                    </div>

                    <div className="bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg overflow-hidden">
                      <div className="bg-blue-600 text-white px-4 py-2 text-sm font-semibold">
                        Full File Replacement: {msg.fileReplacement.preview.preview.file}
                      </div>
                      <div className="p-4 space-y-2 text-sm">
                        <div className="flex justify-between text-gray-600 dark:text-gray-400">
                          <span>Lines: {msg.fileReplacement.preview.summary.old_lines} → {msg.fileReplacement.preview.summary.new_lines}</span>
                          <span>Context files: {msg.fileReplacement.preview.summary.context_files_used}</span>
                        </div>
                        <div className="grid grid-cols-2 gap-4 mt-4">
                          <div>
                            <div className="text-red-600 dark:text-red-400 font-semibold mb-2">Before:</div>
                            <pre className="text-xs bg-red-50 dark:bg-red-900/20 p-3 rounded overflow-x-auto max-h-96 overflow-y-auto">
                              <code>{msg.fileReplacement.preview.preview.old_content}</code>
                            </pre>
                          </div>
                          <div>
                            <div className="text-green-600 dark:text-green-400 font-semibold mb-2">After:</div>
                            <pre className="text-xs bg-green-50 dark:bg-green-900/20 p-3 rounded overflow-x-auto max-h-96 overflow-y-auto">
                              <code>{msg.fileReplacement.preview.preview.new_content}</code>
                            </pre>
                          </div>
                        </div>
                      </div>
                    </div>

                    <div className="flex gap-2 justify-end">
                      <button
                        onClick={() => handleRejectChanges(idx)}
                        disabled={applyingChanges !== null}
                        className="px-4 py-2 bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-900 dark:text-white rounded-lg transition-colors disabled:opacity-50"
                      >
                        Reject
                      </button>
                      <button
                        onClick={() => handleApproveChanges(msg.fileReplacement!.sessionId, idx, "replacement")}
                        disabled={applyingChanges !== null}
                        className="px-4 py-2 bg-green-600 hover:bg-green-700 disabled:bg-green-400 text-white rounded-lg transition-colors"
                      >
                        {applyingChanges === msg.fileReplacement.sessionId ? "Applying..." : "Approve & Replace File"}
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                    <p className="text-xs opacity-70 mt-1">
                      {new Date(msg.timestamp).toLocaleTimeString()}
                    </p>
                  </>
                )}
              </div>
            </div>
          ))
        )}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 dark:bg-gray-700 rounded-lg p-3">
              <div className="flex space-x-2">
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100"></div>
                <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200"></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-gray-200 dark:border-gray-700 p-4">
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message..."
            className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent dark:bg-gray-700 dark:text-white resize-none"
            rows={2}
            disabled={loading}
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 text-white font-semibold rounded-lg transition-colors"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
