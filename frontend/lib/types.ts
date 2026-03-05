export type DocId = "base" | "amendment";

export interface Locator {
  doc_id: DocId;
  section_ref?: string;
  term?: string;
  start_char: number;
  end_char: number;
}

export interface DiffOp {
  op: "eq" | "add" | "del";
  text: string;
}

export interface NumericChange {
  label_guess: string;
  old: string | null;
  new: string | null;
  unit: string;
  old_context: string;
  new_context: string;
}

export type Severity = "high" | "medium" | "low";
export type PatchType = "section" | "definition" | "schedule";

export interface ChangeItem {
  change_type: PatchType;
  target: string;
  heading: string | null;
  severity: Severity;
  concepts: string[];
  old_text: string | null;
  new_text: string | null;
  diff_ops: DiffOp[];
  numeric_changes: NumericChange[];
  old_locator: Locator | null;
  new_locator: Locator | null;
}

export interface Summary {
  total_changes: number;
  section_changes: number;
  definition_changes: number;
  numeric_changes: number;
  high_severity: number;
  med_severity: number;
  low_severity: number;
  top_changes: string[];
}

export interface CompareResult {
  summary: Summary;
  changes: ChangeItem[];
}
