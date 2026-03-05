"use client";

import { Summary } from "@/lib/types";

interface Props {
  summary: Summary;
}

export default function SummaryCards({ summary }: Props) {
  const cards = [
    { label: "Total Changes", value: summary.total_changes },
    { label: "Sections", value: summary.section_changes },
    { label: "Definitions", value: summary.definition_changes },
    { label: "Numeric", value: summary.numeric_changes },
    { label: "High Severity", value: summary.high_severity, color: "text-red-600" },
    { label: "Medium", value: summary.med_severity, color: "text-amber-600" },
    { label: "Low", value: summary.low_severity, color: "text-gray-500" },
  ];

  return (
    <div>
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
        {cards.map((c) => (
          <div
            key={c.label}
            className="bg-white rounded-lg border border-gray-200 p-3 text-center"
          >
            <div className={`text-2xl font-bold ${c.color ?? "text-slate-900"}`}>
              {c.value}
            </div>
            <div className="text-xs text-gray-500 mt-1">{c.label}</div>
          </div>
        ))}
      </div>
      {summary.top_changes.length > 0 && (
        <div className="mt-3 bg-red-50 border border-red-200 rounded-lg p-3">
          <p className="text-xs font-semibold text-red-700 mb-1">Top Changes</p>
          <ul className="text-xs text-red-600 space-y-0.5">
            {summary.top_changes.map((t, i) => (
              <li key={i}>{t}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
