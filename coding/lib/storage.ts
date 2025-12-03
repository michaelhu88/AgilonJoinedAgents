import { Project, ProjectDescription, ChatMessage } from "@/types";

// In-memory storage (will be replaced with database later)
// Use global to persist across hot reloads in development
const globalForStorage = global as typeof globalThis & {
  projects?: Map<string, Project>;
  chatHistory?: Map<string, ChatMessage[]>;
};

const projects = globalForStorage.projects ?? new Map<string, Project>();
const chatHistory = globalForStorage.chatHistory ?? new Map<string, ChatMessage[]>();

if (process.env.NODE_ENV !== 'production') {
  globalForStorage.projects = projects;
  globalForStorage.chatHistory = chatHistory;
}

export function createProject(description: ProjectDescription): string {
  const id = Math.random().toString(36).substring(2, 15);
  const project: Project = {
    id,
    description,
    createdAt: new Date().toISOString(),
  };

  projects.set(id, project);
  chatHistory.set(id, []);

  return id;
}

export function getProject(id: string): Project | undefined {
  return projects.get(id);
}

export function getChatHistory(projectId: string): ChatMessage[] {
  return chatHistory.get(projectId) || [];
}

export function addChatMessage(projectId: string, message: ChatMessage): void {
  const history = chatHistory.get(projectId) || [];
  history.push(message);
  chatHistory.set(projectId, history);
}

export function updateProject(id: string, updates: Partial<Project>): void {
  const project = projects.get(id);
  if (project) {
    projects.set(id, { ...project, ...updates });
  }
}
