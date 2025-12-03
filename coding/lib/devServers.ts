import { ChildProcess } from "child_process";

// Store running dev servers globally
const globalForDevServers = global as typeof globalThis & {
  devServers?: Map<string, ChildProcess>;
};

export const devServers = globalForDevServers.devServers ?? new Map<string, ChildProcess>();

if (process.env.NODE_ENV !== 'production') {
  globalForDevServers.devServers = devServers;
}

// Get next available port starting from 3001
let nextPortCounter = 3001;

export function getNextPort(): number {
  return nextPortCounter++;
}
