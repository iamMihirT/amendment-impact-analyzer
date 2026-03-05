"use client";

import { useRef, useState } from "react";

const ACCEPTED_EXTENSIONS = [".html", ".htm", ".pdf"];
const MAX_FILE_SIZE_MB = 50;
const MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024;

interface Props {
  onCompare: (base: File, amendment: File) => void | Promise<void>;
  loading: boolean;
}

export default function FileUpload({ onCompare, loading }: Props) {
  const [baseFile, setBaseFile] = useState<File | null>(null);
  const [amendmentFile, setAmendmentFile] = useState<File | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);
  const baseRef = useRef<HTMLInputElement>(null);
  const amendRef = useRef<HTMLInputElement>(null);

  const validateFile = (file: File): boolean => {
    const ext = file.name.slice(file.name.lastIndexOf(".")).toLowerCase();
    if (!ACCEPTED_EXTENSIONS.includes(ext)) {
      setFileError(`Unsupported file type "${ext}". Accepted: ${ACCEPTED_EXTENSIONS.join(", ")}`);
      return false;
    }
    if (file.size > MAX_FILE_SIZE_BYTES) {
      setFileError(`File "${file.name}" exceeds the ${MAX_FILE_SIZE_MB} MB limit.`);
      return false;
    }
    setFileError(null);
    return true;
  };

  const handleFile = (setter: (f: File) => void) => (file: File) => {
    if (validateFile(file)) setter(file);
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-8">
      <h2 className="text-lg font-semibold mb-6 text-slate-800">
        Upload Documents
      </h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
        <DropZone
          label="Base Credit Agreement"
          file={baseFile}
          inputRef={baseRef}
          onFile={handleFile(setBaseFile)}
        />
        <DropZone
          label="Amendment"
          file={amendmentFile}
          inputRef={amendRef}
          onFile={handleFile(setAmendmentFile)}
        />
      </div>
      {fileError && (
        <p className="mt-3 text-sm text-red-600">{fileError}</p>
      )}
      <button
        disabled={!baseFile || !amendmentFile || loading}
        onClick={() => baseFile && amendmentFile && onCompare(baseFile, amendmentFile)}
        className="mt-6 w-full py-3 rounded-lg bg-slate-900 text-white font-medium
                   disabled:opacity-40 disabled:cursor-not-allowed hover:bg-slate-800
                   transition-colors"
      >
        {loading ? "Analyzing..." : "Compare"}
      </button>
    </div>
  );
}

function DropZone({
  label,
  file,
  inputRef,
  onFile,
}: {
  label: string;
  file: File | null;
  inputRef: React.RefObject<HTMLInputElement | null>;
  onFile: (f: File) => void;
}) {
  const [dragOver, setDragOver] = useState(false);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const f = e.dataTransfer.files[0];
    if (f) onFile(f);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      inputRef.current?.click();
    }
  };

  return (
    <div
      role="button"
      tabIndex={0}
      aria-label={`Upload ${label}`}
      onDragOver={(e) => {
        e.preventDefault();
        setDragOver(true);
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      onKeyDown={handleKeyDown}
      className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer
                  transition-colors ${
                    dragOver
                      ? "border-blue-400 bg-blue-50"
                      : "border-gray-300 hover:border-gray-400"
                  }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".html,.htm,.pdf"
        aria-label={label}
        className="hidden"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) onFile(f);
        }}
      />
      <p className="text-sm font-medium text-slate-700">{label}</p>
      {file ? (
        <p className="mt-2 text-xs text-green-600 truncate">{file.name}</p>
      ) : (
        <p className="mt-2 text-xs text-gray-400">
          Drop file here or click to browse
        </p>
      )}
    </div>
  );
}
