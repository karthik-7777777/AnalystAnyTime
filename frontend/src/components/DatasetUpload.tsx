import { useRef, useState } from "react";
import { CheckCircle2, FileSpreadsheet, UploadCloud, ArrowLeft } from "lucide-react";
import { Link } from "@tanstack/react-router";
import { useSession, type WorkflowMode } from "@/lib/session";
import { ErrorBox, Panel, Spinner } from "./ui-kit";
import { Button } from "./ui/button";

export function DatasetUpload({ mode }: { mode: WorkflowMode }) {
  const { uploading, uploadError, upload, reset } = useSession();
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [drag, setDrag] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  function select(selected?: File) {
    if (!selected || uploading) return;
    setError(null);
    if (!/\.(csv|xlsx|xls)$/i.test(selected.name)) {
      setFile(null);
      setError("Unsupported file. Use CSV, XLSX, or XLS.");
      return;
    }
    setFile(selected);
  }
  return (
    <div className="mx-auto max-w-2xl space-y-5">
      <Button asChild variant="ghost">
        <Link to="/" onClick={reset}>
          <ArrowLeft /> Back
        </Link>
      </Button>
      <Panel title="Upload dataset" icon={<FileSpreadsheet className="h-4 w-4" />}>
        <div
          onDragOver={(e) => {
            e.preventDefault();
            if (!uploading) setDrag(true);
          }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDrag(false);
            select(e.dataTransfer.files[0]);
          }}
          className={`flex flex-col items-center gap-3 rounded-lg border-2 border-dashed px-5 py-10 text-center transition-colors ${drag ? "border-primary bg-primary/5" : "border-border"}`}
        >
          <UploadCloud className="h-10 w-10 text-primary" />
          <p className="font-medium">Drop your dataset here</p>
          <p className="text-xs text-muted-foreground">CSV, XLSX, XLS</p>
          <Button variant="outline" disabled={uploading} onClick={() => input.current?.click()}>
            Browse files
          </Button>
          <input
            ref={input}
            type="file"
            accept=".csv,.xlsx,.xls"
            aria-label="Select dataset"
            hidden
            onChange={(e) => {
              select(e.target.files?.[0]);
              e.target.value = "";
            }}
          />
        </div>
        <div className="mt-5 space-y-4" aria-live="polite">
          {file && (
            <div className="flex items-center gap-3 rounded-md bg-muted p-3">
              <CheckCircle2 className="h-5 w-5 shrink-0 text-primary" />
              <div className="min-w-0">
                <p className="break-all text-sm font-medium">{file.name}</p>
                <p className="text-xs text-muted-foreground">
                  {formatSize(file.size)} · {uploading ? "Uploading" : "Ready to upload"}
                </p>
              </div>
            </div>
          )}
          {(error || uploadError) && <ErrorBox message={error ?? uploadError ?? "Upload failed"} />}
          {uploading ? (
            <Spinner label="Uploading dataset…" />
          ) : (
            <Button
              disabled={!file}
              onClick={() => {
                if (file) void upload(file, mode);
              }}
            >
              <UploadCloud /> Upload dataset
            </Button>
          )}
        </div>
      </Panel>
    </div>
  );
}
function formatSize(bytes: number) {
  return bytes < 1024
    ? `${bytes} B`
    : bytes < 1024 * 1024
      ? `${(bytes / 1024).toFixed(1)} KB`
      : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
