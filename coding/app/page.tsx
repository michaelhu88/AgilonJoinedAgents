"use client";

import { useEffect, useState } from "react";
import ChatInterface from "@/components/ChatInterface";
import Sandbox from "@/components/Sandbox";
import { Project, ChatMessage } from "@/types";

export default function Home() {
  const [project, setProject] = useState<Project | null>(null);
  const [projectId, setProjectId] = useState<string>("");
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(true);
  const [chatWidth, setChatWidth] = useState(20); // percentage
  const [isDragging, setIsDragging] = useState(false);
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [planTitle, setPlanTitle] = useState<string>("Core Agent Flow");

  const handleCodeApplied = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  // Helper function to auto-clone repository
  const autoCloneRepository = async (projectId: string, repoUrl: string) => {
    try {
      console.log('Auto-cloning repository:', repoUrl);
      const response = await fetch("/api/repo/clone", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ projectId, repoUrl }),
      });

      if (!response.ok) {
        const data = await response.json();
        console.error("Auto-clone failed:", data.error);
      } else {
        console.log("Repository cloned successfully");
      }
    } catch (error) {
      console.error("Error auto-cloning repository:", error);
    }
  };

  // Auto-create default project on mount
  useEffect(() => {
    const initializeWorkspace = async () => {
      try {
        // First, check URL params for plan data (from PlanningAgent navigation)
        const urlParams = new URLSearchParams(window.location.search);
        const encodedPlanData = urlParams.get('planData');

        let erpPlanData = null;
        let projectDescription;

        if (encodedPlanData) {
          try {
            // Decode the base64 URL-encoded plan data
            erpPlanData = JSON.parse(decodeURIComponent(atob(encodedPlanData)));
            // Clean up URL (remove query params)
            window.history.replaceState({}, '', '/');
            console.log('Loaded ERP plan data from URL:', erpPlanData);
          } catch (e) {
            console.error('Failed to parse plan data from URL:', e);
          }
        }

        // Fallback: check localStorage (for backwards compatibility)
        if (!erpPlanData) {
          const erpPlanDataStr = localStorage.getItem('erp_plan_data');
          if (erpPlanDataStr) {
            erpPlanData = JSON.parse(erpPlanDataStr);
            localStorage.removeItem('erp_plan_data');
            console.log('Loaded ERP plan data from localStorage:', erpPlanData);
          }
        }

        if (erpPlanData) {
          // Use ERP plan data
          projectDescription = {
            title: erpPlanData.title,
            summary: erpPlanData.summary,
            stack: erpPlanData.stack,
            features: erpPlanData.features
          };

          // Update the page title
          setPlanTitle(erpPlanData.title || "ERP Development Workspace");

          // Store full plan details for later reference
          if (erpPlanData.fullPlan) {
            sessionStorage.setItem('erp_full_plan', JSON.stringify(erpPlanData.fullPlan));
          }
        } else {
          // Use default project description
          projectDescription = {
            title: "Core Agent Flow",
            summary: "AI-powered development workspace",
            stack: ["Next.js", "TypeScript", "Tailwind CSS"],
            features: ["AI chat", "Live preview", "Code modifications"]
          };
        }

        // Create a default project
        const response = await fetch("/api/createProject", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            description: projectDescription
          }),
        });

        if (!response.ok) {
          throw new Error("Failed to create project");
        }

        const data = await response.json();
        setProjectId(data.projectId);

        // Fetch the created project
        const projectResponse = await fetch(`/api/project/${data.projectId}`);
        if (!projectResponse.ok) {
          throw new Error("Failed to fetch project");
        }

        const projectData = await projectResponse.json();
        setProject(projectData.project);
        setChatHistory(projectData.chatHistory);

        // Auto-clone repository if plan data specified autoClone
        if (erpPlanData && erpPlanData.autoClone && erpPlanData.repoUrl) {
          await autoCloneRepository(data.projectId, erpPlanData.repoUrl);
        }
      } catch (err) {
        console.error("Error initializing workspace:", err);
      } finally {
        setLoading(false);
      }
    };

    initializeWorkspace();
  }, []);

  // Handle dragging to resize panels
  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (!isDragging) return;

      const containerWidth = window.innerWidth;
      const newChatWidth = (e.clientX / containerWidth) * 100;

      // Constrain between 10% and 50%
      const constrainedWidth = Math.min(Math.max(newChatWidth, 10), 50);
      setChatWidth(constrainedWidth);
    };

    const handleMouseUp = () => {
      setIsDragging(false);
    };

    if (isDragging) {
      document.addEventListener("mousemove", handleMouseMove);
      document.addEventListener("mouseup", handleMouseUp);
      document.body.style.cursor = "col-resize";
      document.body.style.userSelect = "none";
    }

    return () => {
      document.removeEventListener("mousemove", handleMouseMove);
      document.removeEventListener("mouseup", handleMouseUp);
      document.body.style.cursor = "";
      document.body.style.userSelect = "";
    };
  }, [isDragging]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto mb-4"></div>
          <p className="text-gray-600 dark:text-gray-400">Loading workspace...</p>
        </div>
      </div>
    );
  }

  if (!project || !projectId) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
            Failed to Initialize Workspace
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Please refresh the page to try again.
          </p>
          <button
            onClick={() => window.location.reload()}
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg transition-colors inline-block"
          >
            Refresh
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col">
      {/* Header */}
      <header className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <h1 className="text-xl font-bold text-gray-900 dark:text-white">
            {planTitle}
          </h1>
          <button
            onClick={() => window.location.reload()}
            className="px-4 py-2 text-sm bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-900 dark:text-white rounded-lg transition-colors"
          >
            Reset Workspace
          </button>
        </div>
      </header>

      {/* Main Content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Chat Panel */}
        <div
          style={{ width: `${chatWidth}%` }}
          className="border-r border-gray-200 dark:border-gray-700"
        >
          <ChatInterface
            projectId={projectId}
            initialMessages={chatHistory}
            onCodeApplied={handleCodeApplied}
          />
        </div>

        {/* Draggable Divider */}
        <div
          onMouseDown={() => setIsDragging(true)}
          className="w-1 bg-gray-200 dark:bg-gray-700 hover:bg-indigo-500 dark:hover:bg-indigo-600 cursor-col-resize transition-colors relative group"
        >
          <div className="absolute inset-y-0 -left-1 -right-1" />
        </div>

        {/* Sandbox Panel */}
        <div style={{ width: `${100 - chatWidth}%` }} className="flex-1">
          <Sandbox
            projectId={projectId}
            project={project}
            refreshTrigger={refreshTrigger}
          />
        </div>
      </div>
    </div>
  );
}
