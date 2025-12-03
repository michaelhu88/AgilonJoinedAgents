import { NextRequest, NextResponse } from "next/server";
import { getProject, updateProject } from "@/lib/storage";
import { devServers, getNextPort } from "@/lib/devServers";
import { exec } from "child_process";
import { promisify } from "util";
import path from "path";
import fs from "fs";

const execAsync = promisify(exec);

export async function POST(request: NextRequest) {
  try {
    const { projectId, repoUrl } = await request.json();

    if (!projectId || !repoUrl) {
      return NextResponse.json(
        { error: "Project ID and repo URL are required" },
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

    // Kill existing dev server if any
    const existingServer = devServers.get(projectId);
    if (existingServer) {
      existingServer.kill();
      devServers.delete(projectId);
    }

    // Update status to cloning
    updateProject(projectId, {
      devServerStatus: "cloning",
      repoUrl
    });

    // Create temp directory for the project
    const tmpDir = path.join(process.cwd(), "tmp", projectId);

    // Clean up if exists
    if (fs.existsSync(tmpDir)) {
      await execAsync(`rm -rf ${tmpDir}`);
    }

    fs.mkdirSync(tmpDir, { recursive: true });

    // Clone the repo
    console.log(`Cloning ${repoUrl} to ${tmpDir}`);
    await execAsync(`git clone ${repoUrl} ${tmpDir}`);

    updateProject(projectId, {
      devServerStatus: "installing",
      repoPath: tmpDir
    });

    // Install dependencies
    console.log(`Installing dependencies for project ${projectId}`);
    await execAsync(`cd ${tmpDir} && npm install`);

    // Assign a port
    const port = getNextPort();

    // Detect the framework from package.json
    const packageJsonPath = path.join(tmpDir, "package.json");
    const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, "utf-8"));

    let devCommand = `PORT=${port} npm run dev`;

    // Check if it's a Vite project
    if (packageJson.devDependencies?.vite || packageJson.dependencies?.vite) {
      devCommand = `cd "${tmpDir}" && npx vite --port ${port} --host --strictPort`;
    }
    // Check if it's Next.js
    else if (packageJson.dependencies?.next || packageJson.devDependencies?.next) {
      devCommand = `cd "${tmpDir}" && PORT=${port} npm run dev`;
    }
    // Check if it's Create React App
    else if (packageJson.dependencies?.["react-scripts"]) {
      devCommand = `cd "${tmpDir}" && PORT=${port} npm start`;
    }
    // Default
    else {
      devCommand = `cd "${tmpDir}" && PORT=${port} npm run dev`;
    }

    updateProject(projectId, {
      devServerPort: port,
      devServerStatus: "running"
    });

    // Start the dev server
    console.log(`Starting dev server on port ${port} for project ${projectId}`);
    console.log(`Using command: ${devCommand}`);
    const devServer = exec(devCommand);

    devServers.set(projectId, devServer);

    // Handle process output
    devServer.stdout?.on('data', (data) => {
      console.log(`[${projectId}] ${data}`);
    });

    devServer.stderr?.on('data', (data) => {
      console.error(`[${projectId}] ${data}`);
    });

    devServer.on('exit', (code) => {
      console.log(`Dev server for project ${projectId} exited with code ${code}`);
      devServers.delete(projectId);
      updateProject(projectId, { devServerStatus: "idle" });
    });

    return NextResponse.json({
      success: true,
      port,
      message: "Repository cloned and dev server started"
    });
  } catch (error) {
    console.error("Error cloning repo:", error);
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Failed to clone repository" },
      { status: 500 }
    );
  }
}
