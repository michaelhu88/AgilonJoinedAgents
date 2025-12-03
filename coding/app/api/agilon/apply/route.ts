import { NextRequest, NextResponse } from "next/server";
import { getProject } from "@/lib/storage";
import { exec } from "child_process";
import { promisify } from "util";

const execAsync = promisify(exec);
const AGILON_BASE_URL = "http://localhost:8002";

export async function POST(request: NextRequest) {
  try {
    const { projectId, sessionId, commitMessage, type } = await request.json();

    if (!projectId || !sessionId) {
      return NextResponse.json(
        { error: "projectId and sessionId are required" },
        { status: 400 }
      );
    }

    // Get project to find repo path
    const project = getProject(projectId);
    if (!project) {
      return NextResponse.json(
        { error: "Project not found" },
        { status: 404 }
      );
    }

    if (!project.repoPath) {
      return NextResponse.json(
        { error: "Project does not have a repository loaded" },
        { status: 400 }
      );
    }

    console.log(`[Agilon] Applying ${type || 'actions'} for session: ${sessionId}`);
    console.log(`[Agilon] Project: ${projectId}`);
    console.log(`[Agilon] Repo: ${project.repoPath}`);

    // Determine which endpoint to call based on type
    const endpoint = type === "replacement"
      ? `${AGILON_BASE_URL}/api/apply-replacement`
      : `${AGILON_BASE_URL}/api/apply-actions`;

    // Call Agilon API to apply actions or replacement
    const agilonResponse = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        session_id: sessionId,
        commit: true,
        commit_message: commitMessage || (type === "replacement" ? "AI file replacement" : "AI code edit"),
      }),
    });

    if (!agilonResponse.ok) {
      const errorData = await agilonResponse.json();
      console.error(`[Agilon] Error applying actions:`, errorData);
      return NextResponse.json(
        { error: errorData.detail || "Failed to apply actions" },
        { status: agilonResponse.status }
      );
    }

    const data = await agilonResponse.json();
    console.log(`[Agilon] ${data.message}`);

    // If edits were successfully applied and committed, push to remote
    if (data.status === "success" && data.details?.committed) {
      try {
        console.log(`[Git] Pushing to remote...`);
        await execAsync(`cd "${project.repoPath}" && git push origin main`);
        console.log(`[Git] Successfully pushed to remote`);

        return NextResponse.json({
          ...data,
          pushed: true,
          message: `${data.message} and pushed to GitHub`,
        });
      } catch (pushError) {
        console.error(`[Git] Push failed:`, pushError);
        return NextResponse.json({
          ...data,
          pushed: false,
          pushError: pushError instanceof Error ? pushError.message : "Push failed",
          message: `${data.message} (local only - push failed)`,
        });
      }
    }

    return NextResponse.json(data);
  } catch (error) {
    console.error("[Agilon] Error applying actions:", error);
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Internal server error" },
      { status: 500 }
    );
  }
}
