"use client";

import { ChangeItem, Severity } from "@/lib/types";

interface Props {
  changes: ChangeItem[];
  selectedIdx: number;
  onSelect: (idx: number) => void;
}

const severityColor: Record<Severity, string> = {
  high: "bg-red-100 text-red-700",
  medium: "bg-amber-100 text-amber-700",
  low: "bg-gray-100 text-gray-600",
};

export default function ChangeList({ changes, selectedIdx, onSelect }: Props) {
  return (
    <div>
      <div className="px-4 py-3 border-b border-gray-100">
        <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
          Changes ({changes.length})
        </h3>
      </div>
      <ul role="listbox" aria-label="Change list">
        {changes.map((c, i) => (
          <li
            key={i}
            role="option"
            tabIndex={0}
            aria-selected={i === selectedIdx}
            onClick={() => onSelect(i)}
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                onSelect(i);
              }
            }}
            className={`px-4 py-3 cursor-pointer border-b border-gray-50
                        hover:bg-gray-50 transition-colors outline-none focus-visible:ring-2 focus-visible:ring-blue-400 ${
                          i === selectedIdx ? "bg-blue-50 border-l-2 border-l-blue-500" : ""
                        }`}
          >
            <div className="text-sm font-medium text-slate-800 truncate">
              {c.target}
            </div>
            {c.heading && (
              <div className="text-xs text-gray-500 truncate">{c.heading}</div>
            )}
            <div className="flex gap-1.5 mt-1.5 flex-wrap">
              <span
                className={`text-[10px] px-1.5 py-0.5 rounded font-medium ${severityColor[c.severity]}`}
              >
                {c.severity.toUpperCase()}
              </span>
              {c.concepts.map((tag) => (
                <span
                  key={tag}
                  className="text-[10px] px-1.5 py-0.5 rounded bg-slate-100 text-slate-600"
                >
                  {tag}
                </span>
              ))}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
