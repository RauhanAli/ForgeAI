"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Project = {
  id: number;
  name: string;
  description: string | null;
  chain: string;
  status: string;
  created_at: string;
};

export default function DashboardPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .listProjects()
      .then(setProjects)
      .catch(() => router.push("/login"))
      .finally(() => setLoading(false));
  }, [router]);

  const statusColor: Record<string, string> = {
    draft: "text-slate-400",
    running: "text-yellow-400",
    completed: "text-green-400",
    failed: "text-red-400",
  };

  return (
    <div className="min-h-screen">
      <nav className="border-b border-slate-800 px-6 py-4 flex items-center justify-between">
        <Link href="/" className="text-forge-500 font-bold text-xl">
          ⚒ ForgeAI
        </Link>
        <div className="flex gap-3">
          <Link
            href="/projects/new"
            className="px-4 py-2 bg-forge-600 hover:bg-forge-500 rounded-lg text-sm font-medium"
          >
            New Project
          </Link>
          <button
            onClick={() => {
              api.logout();
              router.push("/");
            }}
            className="px-4 py-2 text-slate-400 hover:text-white text-sm"
          >
            Sign out
          </button>
        </div>
      </nav>

      <main className="max-w-5xl mx-auto px-6 py-10">
        <h1 className="text-3xl font-bold mb-8">Projects</h1>

        {loading ? (
          <p className="text-slate-400">Loading...</p>
        ) : projects.length === 0 ? (
          <div className="text-center py-20 border border-dashed border-slate-700 rounded-xl">
            <p className="text-slate-400 mb-4">No projects yet</p>
            <Link
              href="/projects/new"
              className="px-6 py-2 bg-forge-600 hover:bg-forge-500 rounded-lg text-sm font-medium"
            >
              Create your first project
            </Link>
          </div>
        ) : (
          <div className="grid gap-4">
            {projects.map((p) => (
              <Link
                key={p.id}
                href={`/projects/${p.id}`}
                className="block p-5 bg-slate-900 border border-slate-800 hover:border-forge-700 rounded-xl transition"
              >
                <div className="flex items-center justify-between">
                  <h2 className="text-lg font-semibold">{p.name}</h2>
                  <span className={`text-sm capitalize ${statusColor[p.status] || ""}`}>
                    {p.status}
                  </span>
                </div>
                <p className="text-slate-400 text-sm mt-1">
                  Chain: {p.chain} · {new Date(p.created_at).toLocaleDateString()}
                </p>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
