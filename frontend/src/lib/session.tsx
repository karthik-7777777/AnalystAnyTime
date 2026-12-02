import {
  createContext,
  useContext,
  useRef,
  useState,
  type ReactNode,
} from "react";

import {
  askQuestion,
  uploadDataset,
  previewCleaning,
  downloadCleanedDataset,
  type AskRequest,
  type AskResult,
  type UploadResult,
  type CleaningOptions,
  type CleaningPreview,
} from "@/services/api";

export type WorkflowMode = "analysis" | "cleaning";

export interface AnalysisTurn {
  question: string;
  request: AskRequest;
  result?: AskResult;
  error?: string;
}

interface SessionState {
  dataset: UploadResult | null;
  sessionId: string | null;
  mode: WorkflowMode | null;
  turns: AnalysisTurn[];
  analyzing: boolean;
  uploading: boolean;
  uploadError: string | null;
  cleaningPreview: CleaningPreview | null;
  cleaning: boolean;
  cleaningError: string | null;
  downloading: boolean;
  downloadError: string | null;
  upload: (file: File, mode: WorkflowMode) => Promise<void>;
  ask: (question: string) => Promise<void>;
  previewClean: (
    options: CleaningOptions,
  ) => Promise<void>;
  downloadClean: (
    options: CleaningOptions,
    format: "csv" | "xlsx",
  ) => Promise<void>;
  reset: () => void;
}

const Ctx = createContext<SessionState | null>(null);

export function SessionProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [dataset, setDataset] = useState<UploadResult | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [mode, setMode] = useState<WorkflowMode | null>(null);
  const [turns, setTurns] = useState<AnalysisTurn[]>([]);
  const [analyzing, setAnalyzing] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const [cleaningPreview, setCleaningPreview] =
    useState<CleaningPreview | null>(null);
  const [cleaning, setCleaning] = useState(false);
  const [cleaningError, setCleaningError] =
    useState<string | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [downloadError, setDownloadError] =
    useState<string | null>(null);

  const generation = useRef(0);
  const busy = useRef(false);

  function reset() {
    generation.current += 1;
    busy.current = false;

    setDataset(null);
    setSessionId(null);
    setMode(null);
    setTurns([]);
    setAnalyzing(false);
    setUploading(false);
    setUploadError(null);

    setCleaningPreview(null);
    setCleaning(false);
    setCleaningError(null);
    setDownloading(false);
    setDownloadError(null);
  }

  async function upload(file: File, nextMode: WorkflowMode) {
    if (busy.current) return;

    busy.current = true;
    const current = generation.current;

    setUploading(true);
    setUploadError(null);

    try {
      const result = await uploadDataset(file, sessionId);

      if (current !== generation.current) return;

      if (!result.datasetId) {
        throw new Error("Upload response did not include a dataset ID.");
      }

      if (!result.sessionId && !sessionId) {
        throw new Error("Upload response did not include a session ID.");
      }

      setDataset(result);
      setSessionId(result.sessionId ?? sessionId);
      setMode(nextMode);
      setTurns([]);
      setCleaningPreview(null);
      setCleaningError(null);
      setDownloadError(null);
    } catch (error) {
      if (current === generation.current) {
        setUploadError(
          error instanceof Error ? error.message : "Upload failed",
        );
      }
    } finally {
      if (current === generation.current) {
        busy.current = false;
        setUploading(false);
      }
    }
  }

  async function ask(question: string) {
    if (
      !dataset ||
      mode !== "analysis" ||
      busy.current ||
      !question.trim()
    ) {
      return;
    }

    busy.current = true;
    const current = generation.current;

    const request: AskRequest = {
      question: question.trim(),
      session_id: sessionId,
      dataset_id: dataset.datasetId,
    };

    const index = turns.length;

    setTurns((previous) => [
      ...previous,
      { question: request.question, request },
    ]);
    setAnalyzing(true);

    try {
      const result = await askQuestion(request);

      if (current !== generation.current) return;

      if (result.sessionId) setSessionId(result.sessionId);

      setTurns((previous) =>
        previous.map((turn, i) =>
          i === index
            ? {
                ...turn,
                result,
                request: {
                  ...request,
                  session_id:
                    result.sessionId ?? request.session_id,
                },
              }
            : turn,
        ),
      );
    } catch (error) {
      if (current === generation.current) {
        setTurns((previous) =>
          previous.map((turn, i) =>
            i === index
              ? {
                  ...turn,
                  error:
                    error instanceof Error
                      ? error.message
                      : "Analysis failed",
                }
              : turn,
          ),
        );
      }
    } finally {
      if (current === generation.current) {
        busy.current = false;
        setAnalyzing(false);
      }
    }
  }

  async function previewClean(options: CleaningOptions) {
    if (
      !dataset?.datasetId ||
      !sessionId ||
      mode !== "cleaning" ||
      busy.current
    ) {
      setCleaningError("Missing session or dataset. Upload your dataset again.");
      return;
    }

    busy.current = true;
    const current = generation.current;

    setCleaning(true);
    setCleaningError(null);
    setDownloadError(null);
    setCleaningPreview(null);

    try {
      const result = await previewCleaning(
        sessionId,
        dataset.datasetId,
        options,
      );

      if (current === generation.current) {
        setCleaningPreview(result);
      }
    } catch (error) {
      if (current === generation.current) {
        setCleaningError(
          error instanceof Error
            ? error.message
            : "Could not generate cleaning preview.",
        );
      }
    } finally {
      if (current === generation.current) {
        busy.current = false;
        setCleaning(false);
      }
    }
  }

  async function downloadClean(
    options: CleaningOptions,
    format: "csv" | "xlsx",
  ) {
    if (
      !dataset?.datasetId ||
      !sessionId ||
      mode !== "cleaning" ||
      busy.current
    ) {
      setDownloadError("Missing session or dataset. Upload your dataset again.");
      return;
    }

    busy.current = true;
    const current = generation.current;

    setDownloading(true);
    setDownloadError(null);

    try {
      await downloadCleanedDataset(
        sessionId,
        dataset.datasetId,
        options,
        format,
      );
    } catch (error) {
      if (current === generation.current) {
        setDownloadError(
          error instanceof Error
            ? error.message
            : "Could not download the cleaned dataset.",
        );
      }
    } finally {
      if (current === generation.current) {
        busy.current = false;
        setDownloading(false);
      }
    }
  }

  return (
    <Ctx.Provider
      value={{
        dataset,
        sessionId,
        mode,
        turns,
        analyzing,
        uploading,
        uploadError,
        cleaningPreview,
        cleaning,
        cleaningError,
        downloading,
        downloadError,
        upload,
        ask,
        previewClean,
        downloadClean,
        reset,
      }}
    >
      {children}
    </Ctx.Provider>
  );
}

export function useSession() {
  const context = useContext(Ctx);

  if (!context) {
    throw new Error("useSession must be used within SessionProvider");
  }

  return context;
}
