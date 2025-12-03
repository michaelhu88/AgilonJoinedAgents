export interface ProjectDescription {
  title: string;
  summary: string;
  stack: string[];
  features: string[];
}

export interface Project {
  id: string;
  description: ProjectDescription;
  createdAt: string;
  repoUrl?: string;
  repoPath?: string;
  devServerPort?: number;
  devServerStatus?: "idle" | "cloning" | "installing" | "running" | "error";
}

export interface AgilonChangePreview {
  line: number;
  old_code: string;
  new_code: string;
}

export interface AgilonFilePreview {
  file: string;
  changes: AgilonChangePreview[];
}

export interface AgilonPreview {
  session_id: string;
  status: string;
  request: string;
  preview: AgilonFilePreview[];
  summary: {
    total_edits: number;
    files_affected: number;
    dropped_edits: number;
  };
}

export interface FileReplacementPreview {
  file: string;
  old_content: string;
  new_content: string;
}

export interface AgilonReplacementPreview {
  session_id: string;
  status: string;
  request: string;
  preview: FileReplacementPreview;
  summary: {
    old_lines: number;
    new_lines: number;
    context_files_used: number;
  };
  context_files: string[];
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  type?: "text" | "code_change" | "file_replacement";
  codeChange?: {
    sessionId: string;
    preview: AgilonPreview;
  };
  fileReplacement?: {
    sessionId: string;
    preview: AgilonReplacementPreview;
  };
}
