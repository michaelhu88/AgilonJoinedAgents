"use client";

import { useState } from "react";
import { AgilonPreview } from "@/types";

interface CodeDiffViewerProps {
  preview: AgilonPreview;
}

export default function CodeDiffViewer({ preview }: CodeDiffViewerProps) {
  const [expandedFiles, setExpandedFiles] = useState<Set<string>>(
    new Set(preview.preview.map(f => f.file))
  );

  const toggleFile = (file: string) => {
    setExpandedFiles(prev => {
      const newSet = new Set(prev);
      if (newSet.has(file)) {
        newSet.delete(file);
      } else {
        newSet.add(file);
      }
      return newSet;
    });
  };

  return (
    <div className="bg-gray-50 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 overflow-hidden">
      {/* Summary Header */}
      <div className="bg-gray-100 dark:bg-gray-700 px-4 py-3 border-b border-gray-200 dark:border-gray-600">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
              Proposed Changes
            </span>
            <span className="px-2 py-1 text-xs bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 rounded">
              {preview.summary.total_edits} edit{preview.summary.total_edits !== 1 ? 's' : ''}
            </span>
            <span className="px-2 py-1 text-xs bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300 rounded">
              {preview.summary.files_affected} file{preview.summary.files_affected !== 1 ? 's' : ''}
            </span>
          </div>
        </div>
      </div>

      {/* File Changes */}
      <div className="divide-y divide-gray-200 dark:divide-gray-700">
        {preview.preview.map((filePreview) => (
          <div key={filePreview.file} className="bg-white dark:bg-gray-800">
            {/* File Header */}
            <button
              onClick={() => toggleFile(filePreview.file)}
              className="w-full px-4 py-3 flex items-center justify-between hover:bg-gray-50 dark:hover:bg-gray-750 transition-colors"
            >
              <div className="flex items-center gap-2">
                <span className={`transform transition-transform ${expandedFiles.has(filePreview.file) ? 'rotate-90' : ''}`}>
                  ▶
                </span>
                <span className="font-mono text-sm text-gray-900 dark:text-gray-100">
                  {filePreview.file}
                </span>
                <span className="px-2 py-0.5 text-xs bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400 rounded">
                  {filePreview.changes.length} change{filePreview.changes.length !== 1 ? 's' : ''}
                </span>
              </div>
            </button>

            {/* File Diff Content */}
            {expandedFiles.has(filePreview.file) && (
              <div className="border-t border-gray-200 dark:border-gray-700">
                {filePreview.changes.map((change, idx) => (
                  <div
                    key={idx}
                    className="grid grid-cols-2 gap-0 text-sm font-mono"
                  >
                    {/* Old Code */}
                    <div className="bg-red-50 dark:bg-red-900/20 border-r border-gray-200 dark:border-gray-700">
                      <div className="px-4 py-2 bg-red-100 dark:bg-red-900/30 border-b border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 text-xs font-semibold">
                        Line {change.line} (Before)
                      </div>
                      <div className="px-4 py-2">
                        <pre className="text-red-800 dark:text-red-200 whitespace-pre-wrap break-all">
                          {change.old_code || "(empty)"}
                        </pre>
                      </div>
                    </div>

                    {/* New Code */}
                    <div className="bg-green-50 dark:bg-green-900/20">
                      <div className="px-4 py-2 bg-green-100 dark:bg-green-900/30 border-b border-green-200 dark:border-green-800 text-green-700 dark:text-green-300 text-xs font-semibold">
                        Line {change.line} (After)
                      </div>
                      <div className="px-4 py-2">
                        <pre className="text-green-800 dark:text-green-200 whitespace-pre-wrap break-all">
                          {change.new_code || "(deleted)"}
                        </pre>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
