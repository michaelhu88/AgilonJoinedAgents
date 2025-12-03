import { NextRequest, NextResponse } from "next/server";
import { getProject, updateProject } from "@/lib/storage";
import { devServers } from "@/lib/devServers";
import { exec } from "child_process";
import { promisify } from "util";

const execAsync = promisify(exec);

export async function POST(request: NextRequest) {
  try {
    const { projectId } = await request.json();

    if (!projectId) {
      return NextResponse.json(
        { error: "Project ID is required" },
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

    if (!project.devServerPort) {
      return NextResponse.json(
        { error: "No dev server is running for this project" },
        { status: 400 }
      );
    }

    console.log(`[Stop] Stopping dev server on port ${project.devServerPort} for project ${projectId}`);

    // Try to kill from devServers Map first
    const devServer = devServers.get(projectId);
    if (devServer) {
      try {
        devServer.kill();
        devServers.delete(projectId);
        console.log(`[Stop] Killed dev server process from Map`);
      } catch (err) {
        console.log(`[Stop] Failed to kill from Map, trying lsof:`, err);
      }
    }

    // Fallback: Kill by port using lsof
    try {
      await execAsync(`lsof -ti:${project.devServerPort} | xargs kill -9 2>/dev/null || true`);
      console.log(`[Stop] Successfully killed dev server on port ${project.devServerPort}`);
    } catch (killError) {
      // Process might already be dead, that's okay
      console.log(`[Stop] Process on port ${project.devServerPort} may already be stopped`);
    }

    // Update project status
    updateProject(projectId, {
      devServerStatus: "idle",
      devServerPort: undefined,
    });

    return NextResponse.json({
      success: true,
      message: "Dev server stopped successfully"
    });
  } catch (error) {
    console.error("Error stopping dev server:", error);
    return NextResponse.json(
      { error: "Failed to stop dev server" },
      { status: 500 }
    );
  }
}
