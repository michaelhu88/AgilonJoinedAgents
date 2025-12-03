import { NextRequest, NextResponse } from "next/server";
import { getProject } from "@/lib/storage";

const AGILON_BASE_URL = "http://localhost:8002";

export async function POST(request: NextRequest) {
  try {
    const { projectId, request: userRequest } = await request.json();

    if (!projectId || !userRequest) {
      return NextResponse.json(
        { error: "projectId and request are required" },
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

    console.log(`[Agilon] Proposing actions for project ${projectId}`);
    console.log(`[Agilon] Request: ${userRequest}`);
    console.log(`[Agilon] Repo path: ${project.repoPath}`);

    // Call Agilon API with NEW endpoint that supports file creation
    const agilonResponse = await fetch(`${AGILON_BASE_URL}/api/propose-actions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        request: userRequest,
        repo_path: project.repoPath,
      }),
    });

    if (!agilonResponse.ok) {
      const errorData = await agilonResponse.json();
      console.error(`[Agilon] Error:`, errorData);
      return NextResponse.json(
        { error: errorData.detail || "Failed to generate actions" },
        { status: agilonResponse.status }
      );
    }

    const data = await agilonResponse.json();

    console.log(`[Agilon] Session created: ${data.session_id}`);
    const summary = data.summary;
    console.log(`[Agilon] ${summary.files_created || 0} files created, ${summary.files_modified || 0} files modified (${summary.total_edits || 0} edits)`);

    return NextResponse.json(data);
  } catch (error) {
    console.error("[Agilon] Error proposing actions:", error);
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Internal server error" },
      { status: 500 }
    );
  }
}
