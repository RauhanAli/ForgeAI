"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { api } from "@/lib/api";

const EXAMPLE = `Build an ERC4626 vault.
Requirements:
- Upgradeable (UUPS)
- Multi-sig admin
- Base chain
- Foundry tests
- Audit report`;

export default function NewProjectPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setLoading(true);
    setError("");
    const form = new FormData(e.currentTarget);
    try {
      const project = await api.createProject({
        name: form.get("name") as string,
        description: (form.get("description") as string) || undefined,
        requirements: form.get("requirements") as string,
        chain: form.get("chain") as string,
      });
      router.push(`/projects/${(project as { id: number }).id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create project");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen">
      <nav className="border-b border-slate-800 px-6 py-4">
        <Link href="/dashboard" className="text-forge-500 font-bold text-xl">
          ⚒ ForgeAI
        </Link>
      </nav>

      <main className="max-w-3xl mx-auto px-6 py-10">
        <h1 className="text-3xl font-bold mb-2">New Project</h1>
        <p className="text-slate-400 mb-8">
          Describe what you want to build. ForgeAI agents will handle the rest.
        </p>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-sm text-slate-400 mb-1">Project name</label>
            <input
              name="name"
              required
              placeholder="ERC4626 Vault"
              className="w-full px-4 py-3 bg-slate-900 border border-slate-700 rounded-lg focus:outline-none focus:border-forge-500"
            />
          </div>

          <div>
            <label className="block text-sm text-slate-400 mb-1">Chain</label>
            <select
              name="chain"
              className="w-full px-4 py-3 bg-slate-900 border border-slate-700 rounded-lg focus:outline-none focus:border-forge-500"
            >
              <option value="base">Base</option>
              <option value="ethereum">Ethereum</option>
              <option value="arbitrum">Arbitrum</option>
              <option value="polygon">Polygon</option>
            </select>
          </div>

          <div>
            <label className="block text-sm text-slate-400 mb-1">Description (optional)</label>
            <input
              name="description"
              placeholder="Yield-bearing vault for USDC"
              className="w-full px-4 py-3 bg-slate-900 border border-slate-700 rounded-lg focus:outline-none focus:border-forge-500"
            />
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="text-sm text-slate-400">Requirements</label>
              <button
                type="button"
                onClick={() => {
                  const ta = document.querySelector<HTMLTextAreaElement>('textarea[name="requirements"]');
                  if (ta) ta.value = EXAMPLE;
                }}
                className="text-xs text-forge-400 hover:underline"
              >
                Use example
              </button>
            </div>
            <textarea
              name="requirements"
              required
              rows={10}
              placeholder="Describe your protocol requirements..."
              className="w-full px-4 py-3 bg-slate-900 border border-slate-700 rounded-lg focus:outline-none focus:border-forge-500 font-mono text-sm"
            />
          </div>

          {error && <p className="text-red-400 text-sm">{error}</p>}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-forge-600 hover:bg-forge-500 disabled:opacity-50 rounded-lg font-medium"
          >
            {loading ? "Creating..." : "Create Project"}
          </button>
        </form>
      </main>
    </div>
  );
}
