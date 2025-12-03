import { NextRequest, NextResponse } from "next/server";
import { generateProjectDescription } from "@/lib/gemini";

export async function POST(request: NextRequest) {
  try {
    const { idea } = await request.json();

    if (!idea || typeof idea !== "string" || !idea.trim()) {
      return NextResponse.json(
        { error: "Project idea is required" },
        { status: 400 }
      );
    }

    const projectDescription = await generateProjectDescription(idea);

    return NextResponse.json(projectDescription);
  } catch (error) {
    console.error("Error generating project description:", error);
    return NextResponse.json(
      { error: "Failed to generate project description" },
      { status: 500 }
    );
  }
}
