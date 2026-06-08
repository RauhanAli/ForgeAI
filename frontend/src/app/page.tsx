"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";

const AGENTS = [
  "Planner",
  "Architecture",
  "Contract",
  "Testing",
  "Security",
  "Deployment",
  "Documentation",
];

export default function HomePage() {
  const [authed, setAuthed] = useState(false);

  useEffect(() => {
    api.me()
      .then(() => setAuthed(true))
      .catch(() => setAuthed(false));
  }, []);

  return (
    <div className="min-h-screen">
      <nav className="border-b border-slate-800 px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-2xl font-bold text-forge-500">⚒ ForgeAI</span>
        </div>
        <div className="flex gap-3">
          {authed ? (
            <Link
              href="/dashboard"
              className="px-4 py-2 bg-forge-600 hover:bg-forge-500 rounded-lg text-sm font-medium"
            >
              Dashboard
            </Link>
          ) : (
            <>
              <Link href="/login" className="px-4 py-2 text-slate-300 hover:text-white text-sm">
                Sign in
              </Link>
              <Link
                href="/register"
                className="px-4 py-2 bg-forge-600 hover:bg-forge-500 rounded-lg text-sm font-medium"
              >
                Get started
              </Link>
            </>
          )}
        </div>
      </nav>

      <main className="max-w-5xl mx-auto px-6 py-20 text-center">
        <h1 className="text-5xl font-bold mb-6 bg-gradient-to-r from-forge-400 to-teal-300 bg-clip-text text-transparent">
          Autonomous Web3 Engineering
        </h1>
        <p className="text-xl text-slate-400 mb-10 max-w-2xl mx-auto">
          Say &ldquo;Build an ERC4626 vault on Base&rdquo; and ForgeAI plans architecture,
          writes contracts, runs tests, audits, deploys, and documents — without manual coding.
        </p>
        <Link
          href="/register"
          className="inline-block px-8 py-3 bg-forge-600 hover:bg-forge-500 rounded-xl text-lg font-semibold"
        >
          Start Building
        </Link>

        <div className="mt-20">
          <h2 className="text-sm uppercase tracking-widest text-slate-500 mb-8">Agent Pipeline</h2>
          <div className="flex flex-wrap justify-center items-center gap-2">
            {AGENTS.map((agent, i) => (
              <div key={agent} className="flex items-center gap-2">
                <span className="px-4 py-2 bg-slate-800 border border-slate-700 rounded-lg text-sm">
                  {agent}
                </span>
                {i < AGENTS.length - 1 && <span className="text-slate-600">→</span>}
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}
