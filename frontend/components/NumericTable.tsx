"use client";

import { useMemo } from "react";
import { ChangeItem } from "@/lib/types";

interface Props {
  changes: ChangeItem[];
  onSelect: (idx: number) => void;
}

export default function NumericTable({ changes, onSelect }: Props) {
  const rows = useMemo(() => {
    const result: { changeIdx: number; label: string; old: string; newVal: string; unit: string; section: string }[] = [];
    changes.forEach((c, ci) => {
      c.numeric_changes.forEach((n) => {
        result.push({
          changeIdx: ci,
          label: n.label_guess,
          old: n.old ?? "—",
          newVal: n.new ?? "—",
          unit: n.unit,
          section: c.target,
        });
      });
    });
    return result;
  }, [changes]);

  if (rows.length === 0) return null;

  return (
    <div>
      <h3 className="text-sm font-semibold text-slate-700 mb-2">
        Numeric Changes
      </h3>
      <div className="overflow-x-auto rounded-lg border border-gray-200">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
            <tr>
              <th className="px-4 py-2 text-left">Label</th>
              <th className="px-4 py-2 text-right">Old</th>
              <th className="px-4 py-2 text-right">New</th>
              <th className="px-4 py-2 text-left">Unit</th>
              <th className="px-4 py-2 text-left">Section</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr
                key={i}
                tabIndex={0}
                role="button"
                onClick={() => onSelect(r.changeIdx)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    onSelect(r.changeIdx);
                  }
                }}
                className="border-t border-gray-100 hover:bg-blue-50 cursor-pointer transition-colors outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-blue-400"
              >
                <td className="px-4 py-2 font-medium text-slate-800">{r.label}</td>
                <td className="px-4 py-2 text-right text-red-600">{r.old}</td>
                <td className="px-4 py-2 text-right text-green-600">{r.newVal}</td>
                <td className="px-4 py-2 text-gray-500">{r.unit}</td>
                <td className="px-4 py-2 text-gray-500">{r.section}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
