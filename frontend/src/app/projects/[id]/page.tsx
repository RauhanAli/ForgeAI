"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";

const PIPELINE = [
  "planner",
  "architecture",
  "contract",
  "testing",
  "security",
  "deployment",
  "documentation",
];

export default function ProjectDetailPage() {
  const params = useParams();
  const projectId = Number(params.id);
  const [project, setProject] = useState<{
    id: number;
    name: string;
    requirements: string;
    chain: string;
    status: string;
  } | null>(null);
  const [workflow, setWorkflow] = useState<{
    status: string;
    current_agent: string | null;
    tasks: Array<{ agent_type: string; name: string; status: string }>;
    artifacts: Array<{
      artifact_type: string;
      name: string;
      path: string | null;
      content: string | null;
    }>;
    error: string | null;
  } | null>(null);
  const [running, setRunning] = useState(false);
  const [selectedArtifact, setSelectedArtifact] = useState<string | null>(null);
  const [autoDeploy, setAutoDeploy] = useState(false);

  const loadWorkflow = useCallback(async () => {
    try {
      const wf = await api.getLatestWorkflow(projectId);
      setWorkflow(wf);
    } catch {
      setWorkflow(null);
    }
  }, [projectId]);

  useEffect(() => {
    api.getProject(projectId).then(setProject).catch(() => {});
    loadWorkflow();
  }, [projectId, loadWorkflow]);

  useEffect(() => {
    if (workflow?.status === "running" || workflow?.status === "pending") {
      const interval = setInterval(loadWorkflow, 3000);
      return () => clearInterval(interval);
    }
  }, [workflow?.status, loadWorkflow]);

  async function handleRun() {
    setRunning(true);
    try {
      await api.startWorkflow(projectId, autoDeploy);
      await loadWorkflow();
    } finally {
      setRunning(false);
    }
  }

  const currentIdx = PIPELINE.indexOf(workflow?.current_agent || "");

  return (
    <div className="min-h-screen">
      <nav className="border-b border-slate-800 px-6 py-4">
        <Link href="/dashboard" className="text-forge-500 font-bold text-xl">
          ⚒ ForgeAI
        </Link>
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-10">
        {project && (
          <>
            <div className="flex items-start justify-between mb-8">
              <div>
                <h1 className="text-3xl font-bold">{project.name}</h1>
                <p className="text-slate-400 mt-1">
                  {project.chain} · Status:{" "}
                  <span className="capitalize text-forge-400">{project.status}</span>
                </p>
              </div>
              <div className="flex items-center gap-4">
                <label className="flex items-center gap-2 text-sm text-slate-400">
                  <input
                    type="checkbox"
                    checked={autoDeploy}
                    onChange={(e) => setAutoDeploy(e.target.checked)}
                    className="rounded"
                  />
                  Auto-deploy
                </label>
                <button
                  onClick={handleRun}
                  disabled={running || workflow?.status === "running" || workflow?.status === "pending"}
                  className="px-6 py-2 bg-forge-600 hover:bg-forge-500 disabled:opacity-50 rounded-lg font-medium"
                >
                  {workflow?.status === "running" || workflow?.status === "pending"
                    ? "Running..."
                    : running
                      ? "Starting..."
                      : "Run Pipeline"}
                </button>
              </div>
            </div>

            <div className="mb-8 p-4 bg-slate-900 border border-slate-800 rounded-xl">
              <h2 className="text-sm text-slate-500 uppercase tracking-widest mb-3">
                Requirements
              </h2>
              <pre className="text-sm text-slate-300 whitespace-pre-wrap font-mono">
                {project.requirements}
              </pre>
            </div>
          </>
        )}

        {workflow && (
          <>
            <h2 className="text-lg font-semibold mb-4">Agent Pipeline</h2>
            <div className="flex flex-wrap gap-2 mb-8">
              {PIPELINE.map((agent, i) => {
                const isActive = workflow.current_agent === agent;
                const isDone =
                  workflow.status === "completed" ||
                  (currentIdx >= 0 && i < currentIdx) ||
                  workflow.tasks.some((t) => t.agent_type === agent && t.status === "completed");
                return (
                  <div
                    key={agent}
                    className={`px-3 py-1.5 rounded-lg text-sm capitalize border ${
                      isActive
                        ? "border-forge-500 bg-forge-900/30 text-forge-300"
                        : isDone
                          ? "border-green-800 bg-green-900/20 text-green-400"
                          : "border-slate-700 text-slate-500"
                    }`}
                  >
                    {agent}
                  </div>
                );
              })}
            </div>

            {workflow.error && (
              <div className="mb-6 p-4 bg-red-900/20 border border-red-800 rounded-xl text-red-300 text-sm">
                {workflow.error}
              </div>
            )}

            {workflow.artifacts.length > 0 && (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div className="lg:col-span-1 space-y-2">
                  <h2 className="text-lg font-semibold mb-2">Artifacts</h2>
                  {workflow.artifacts.map((a) => (
                    <button
                      key={a.name}
                      onClick={() => setSelectedArtifact(a.name)}
                      className={`w-full text-left px-3 py-2 rounded-lg text-sm border transition ${
                        selectedArtifact === a.name
                          ? "border-forge-500 bg-forge-900/20"
                          : "border-slate-800 hover:border-slate-600"
                      }`}
                    >
                      <span className="text-slate-500 text-xs uppercase">{a.artifact_type}</span>
                      <div className="truncate">{a.path || a.name}</div>
                    </button>
                  ))}
                </div>
                <div className="lg:col-span-2">
                  <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 min-h-[400px]">
                    {selectedArtifact ? (
                      <pre className="text-xs text-slate-300 whitespace-pre-wrap font-mono overflow-auto max-h-[600px]">
                        {workflow.artifacts.find((a) => a.name === selectedArtifact)?.content ||
                          "No content"}
                      </pre>
                    ) : (
                      <p className="text-slate-500 text-sm">Select an artifact to preview</p>
                    )}
                  </div>
                </div>
              </div>
            )}
          </>
        )}

        {!workflow && project && (
          <p className="text-slate-400">
            No workflow yet. Click &ldquo;Run Pipeline&rdquo; to start the agent chain.
          </p>
        )}
      </main>
    </div>
  );
}
