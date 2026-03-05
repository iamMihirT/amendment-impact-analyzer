"use client";

import { ChangeItem } from "@/lib/types";

interface Props {
  change: ChangeItem;
}

export default function DiffViewer({ change }: Props) {
  return (
    <div>
      <h3 className="text-lg font-semibold text-slate-800 mb-1">
        {change.target}
        {change.heading && (
          <span className="text-gray-400 font-normal ml-2 text-base">
            {change.heading}
          </span>
        )}
      </h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
        <div>
          <div className="text-xs font-semibold text-gray-500 mb-1 uppercase">
            Original (Base)
          </div>
          <div className="bg-white border border-gray-200 rounded-lg p-4 text-sm leading-relaxed font-mono whitespace-pre-wrap max-h-[60vh] overflow-y-auto">
            {change.diff_ops.map((op, i) => {
              if (op.op === "del")
                return (
                  <span key={i} className="bg-red-100 text-red-800 line-through decoration-red-400/60">
                    {op.text}
                  </span>
                );
              if (op.op === "eq") return <span key={i}>{op.text}</span>;
              return null;
            })}
          </div>
        </div>
        <div>
          <div className="text-xs font-semibold text-gray-500 mb-1 uppercase">
            Amended (New)
          </div>
          <div className="bg-white border border-gray-200 rounded-lg p-4 text-sm leading-relaxed font-mono whitespace-pre-wrap max-h-[60vh] overflow-y-auto">
            {change.diff_ops.map((op, i) => {
              if (op.op === "add")
                return (
                  <span key={i} className="bg-green-100 text-green-800 underline decoration-green-400/60">
                    {op.text}
                  </span>
                );
              if (op.op === "eq") return <span key={i}>{op.text}</span>;
              return null;
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
