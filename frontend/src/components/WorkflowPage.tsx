import { Link } from "@tanstack/react-router";
import { ArrowLeft, CheckCircle2, UploadCloud } from "lucide-react";

import { useSession, type WorkflowMode } from "@/lib/session";
import { DatasetUpload } from "./DatasetUpload";
import { AnalysisWorkspace } from "./AnalysisWorkspace";
import { CleaningWorkspace } from "./CleaningWorkspace";
import { PageHeader } from "./PageHeader";
import { Button } from "./ui/button";

export function WorkflowPage({ mode }: { mode: WorkflowMode }) {
  const session = useSession();
  const ready = Boolean(session.dataset && session.mode === mode);

  return (
    <>
      <PageHeader
        title={mode === "analysis" ? "Data Analysis" : "Data Cleaning"}
        subtitle={
          ready ? (session.dataset?.filename ?? "") : "Upload a dataset"
        }
      />

      {!ready ? (
        <DatasetUpload key={mode} mode={mode} />
      ) : (
        <div className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <Button asChild variant="ghost">
              <Link to="/">
                <ArrowLeft /> Home
              </Link>
            </Button>

            <Button variant="outline" onClick={session.reset}>
              <UploadCloud /> Start another dataset
            </Button>
          </div>

          <div
            className="flex flex-wrap items-center gap-3 rounded-md bg-secondary px-4 py-3 text-sm text-secondary-foreground"
            role="status"
          >
            <CheckCircle2 className="h-4 w-4 shrink-0" />
            <span>Upload complete</span>

            {session.dataset?.rowCount != null && (
              <span>
                {session.dataset.rowCount.toLocaleString()} rows
              </span>
            )}

            {session.dataset?.columnCount != null && (
              <span>{session.dataset.columnCount} columns</span>
            )}
          </div>

          {mode === "analysis" ? (
            <AnalysisWorkspace />
          ) : (
            <CleaningWorkspace />
          )}
        </div>
      )}
    </>
  );
}
