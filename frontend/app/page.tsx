"use client";

import { useState } from "react";
import { CompareResult } from "@/lib/types";
import { compareDocuments } from "@/lib/api";
import FileUpload from "@/components/FileUpload";
import SummaryCards from "@/components/Summary";
import ChangeList from "@/components/ChangeList";
import DiffViewer from "@/components/DiffViewer";
import NumericTable from "@/components/NumericTable";

export default function Home() {
  const [result, setResult] = useState<CompareResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedIdx, setSelectedIdx] = useState<number>(0);

  const handleCompare = async (baseFile: File, amendmentFile: File) => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await compareDocuments(baseFile, amendmentFile);
      setResult(data);
      setSelectedIdx(0);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  };

  const selected = result?.changes[selectedIdx] ?? null;

  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <header className="bg-slate-900 text-white px-6 py-4 flex items-center gap-4">
        <h1 className="text-xl font-bold tracking-tight">
          Amendment Impact Analyzer
        </h1>
        <span className="text-slate-400 text-sm">
          Credit-doc compare with grounded citations
        </span>
      </header>

      {!result && (
        <div className="flex-1 flex items-center justify-center p-8">
          <div className="w-full max-w-2xl">
            <FileUpload onCompare={handleCompare} loading={loading} />
            {error && (
              <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm flex justify-between items-start">
                <span>{error}</span>
                <button
                  onClick={() => setError(null)}
                  className="ml-3 text-red-400 hover:text-red-600 text-lg leading-none"
                  aria-label="Dismiss error"
                >
                  &times;
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {result && (
        <div className="flex-1 flex flex-col">
          <div className="px-6 pt-4">
            <SummaryCards summary={result.summary} />
            <button
              onClick={() => {
                setResult(null);
                setSelectedIdx(0);
              }}
              className="mt-3 text-sm text-slate-500 hover:text-slate-800 underline"
            >
              Upload new documents
            </button>
          </div>

          <div className="flex flex-1 mt-4 border-t border-gray-200 overflow-hidden">
            <aside className="w-72 border-r border-gray-200 overflow-y-auto bg-white">
              <ChangeList
                changes={result.changes}
                selectedIdx={selectedIdx}
                onSelect={setSelectedIdx}
              />
            </aside>
            <main className="flex-1 overflow-y-auto p-6 flex flex-col gap-6">
              {selected && (
                <>
                  <DiffViewer change={selected} />
                  {result.changes.some((c) => c.numeric_changes.length > 0) && (
                    <NumericTable
                      changes={result.changes}
                      onSelect={setSelectedIdx}
                    />
                  )}
                </>
              )}
              {!selected && (
                <div className="text-gray-400 text-center mt-20">
                  Select a change from the sidebar
                </div>
              )}
            </main>
          </div>
        </div>
      )}
    </div>
  );
}
