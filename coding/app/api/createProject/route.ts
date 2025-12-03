import { NextRequest, NextResponse } from "next/server";
import { createProject } from "@/lib/storage";
import { ProjectDescription } from "@/types";

export async function POST(request: NextRequest) {
  try {
    const { description } = await request.json();

    if (!description || typeof description !== "object") {
      return NextResponse.json(
        { error: "Project description is required" },
        { status: 400 }
      );
    }

    const projectId = createProject(description as ProjectDescription);

    return NextResponse.json({ projectId });
  } catch (error) {
    console.error("Error creating project:", error);
    return NextResponse.json(
      { error: "Failed to create project" },
      { status: 500 }
    );
  }
}
