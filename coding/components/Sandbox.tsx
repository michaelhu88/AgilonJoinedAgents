"use client";

import { useState, useEffect } from "react";
import { Project } from "@/types";

interface SandboxProps {
  projectId: string;
  project: Project;
  refreshTrigger?: number;
}

export default function Sandbox({ projectId, project, refreshTrigger }: SandboxProps) {
  const [repoUrl, setRepoUrl] = useState(project.repoUrl || "");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [devServerStatus, setDevServerStatus] = useState(project.devServerStatus || "idle");
  const [devServerPort, setDevServerPort] = useState(project.devServerPort);
  const [iframeKey, setIframeKey] = useState(0);

  // Poll for project updates
  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`/api/project/${projectId}`);
        if (response.ok) {
          const data = await response.json();
          setDevServerStatus(data.project.devServerStatus || "idle");
          setDevServerPort(data.project.devServerPort);
        }
      } catch (err) {
        console.error("Error polling project status:", err);
      }
    }, 2000);

    return () => clearInterval(interval);
  }, [projectId]);

  // Auto-refresh iframe when code changes are applied
  useEffect(() => {
    if (refreshTrigger !== undefined && refreshTrigger > 0) {
      console.log("[Sandbox] Auto-refreshing iframe after code changes");
      setIframeKey(prev => prev + 1);
    }
  }, [refreshTrigger]);

  const handleCloneRepo = async () => {
    if (!repoUrl.trim()) {
      setError("Please enter a repository URL");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/repo/clone", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          projectId,
          repoUrl,
        }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.error || "Failed to clone repository");
      }

      const data = await response.json();
      setDevServerPort(data.port);
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  const handleStopServer = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/repo/stop", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          projectId,
        }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.error || "Failed to stop server");
      }

      setDevServerPort(undefined);
      setDevServerStatus("idle");
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  const [htmlContent] = useState(`
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Preview</title>
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      padding: 2rem;
      max-width: 800px;
      margin: 0 auto;
    }
    .container {
      text-align: center;
    }
    h1 {
      color: #4f46e5;
      margin-bottom: 1rem;
    }
    p {
      color: #6b7280;
      line-height: 1.6;
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>Preview Sandbox</h1>
    <p>Your project preview will appear here.</p>
    <p>Chat with AI to start building features, and they will be rendered in this sandbox.</p>
  </div>
</body>
</html>
  `);

  const getStatusColor = () => {
    switch (devServerStatus) {
      case "cloning": return "text-blue-600";
      case "installing": return "text-yellow-600";
      case "running": return "text-green-600";
      case "error": return "text-red-600";
      default: return "text-gray-600";
    }
  };

  const getStatusText = () => {
    switch (devServerStatus) {
      case "cloning": return "Cloning repository...";
      case "installing": return "Installing dependencies...";
      case "running": return "Running";
      case "error": return "Error";
      default: return "Idle";
    }
  };

  return (
    <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 p-4">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
            Preview
          </h2>
          <div className="flex items-center gap-2">
            {devServerStatus !== "idle" && (
              <span className={`text-sm font-medium ${getStatusColor()}`}>
                {getStatusText()}
              </span>
            )}
            {devServerPort && devServerStatus === "running" && (
              <>
                <button
                  onClick={() => setIframeKey(prev => prev + 1)}
                  className="px-3 py-1 text-sm bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-900 dark:text-white rounded transition-colors"
                >
                  Refresh
                </button>
                <button
                  onClick={handleStopServer}
                  disabled={loading}
                  className="px-3 py-1 text-sm bg-red-500 hover:bg-red-600 disabled:bg-red-300 text-white rounded transition-colors"
                >
                  Stop
                </button>
              </>
            )}
          </div>
        </div>

        {!devServerPort && (
          <div>
            <div className="flex gap-2 mb-2">
              <input
                type="text"
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                placeholder="GitHub repo URL (e.g., https://github.com/user/repo.git)"
                className="flex-1 px-3 py-2 text-sm border border-gray-300 dark:border-gray-600 rounded focus:ring-2 focus:ring-indigo-500 focus:border-transparent dark:bg-gray-700 dark:text-white"
                disabled={loading}
              />
              <button
                onClick={handleCloneRepo}
                disabled={loading || !repoUrl.trim()}
                className="px-4 py-2 text-sm bg-indigo-600 hover:bg-indigo-700 disabled:bg-indigo-400 text-white rounded transition-colors"
              >
                {loading ? "Loading..." : "Load Repo"}
              </button>
            </div>
            <button
              onClick={() => setRepoUrl("https://github.com/michaelhu88/updated-base-m1.git")}
              disabled={loading}
              className="text-xs text-indigo-600 dark:text-indigo-400 hover:underline"
            >
              Use demo repo
            </button>
          </div>
        )}

        {error && (
          <p className="mt-2 text-sm text-red-600 dark:text-red-400">{error}</p>
        )}
      </div>

      <div className="flex-1 p-4">
        {devServerPort && devServerStatus === "running" ? (
          <iframe
            key={iframeKey}
            id="preview-iframe"
            src={`http://localhost:${devServerPort}`}
            className="w-full h-full bg-white rounded-lg border border-gray-200 dark:border-gray-700"
            title="Preview Sandbox"
          />
        ) : (
          <iframe
            id="preview-iframe"
            srcDoc={htmlContent}
            className="w-full h-full bg-white rounded-lg border border-gray-200 dark:border-gray-700"
            sandbox="allow-scripts allow-same-origin"
            title="Preview Sandbox"
          />
        )}
      </div>
    </div>
  );
}
