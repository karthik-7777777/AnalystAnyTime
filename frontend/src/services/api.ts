// API service layer for the AnalystAnyTime FastAPI backend.
// All network calls live here; UI components never call fetch directly.

const BASE_URL = (
  import.meta.env.VITE_API_BASE_URL as string | undefined
)?.replace(/\/+$/, "") ?? "";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function ensureBase() {
  if (!BASE_URL) {
    throw new ApiError(
      "Backend URL is missing. Check frontend/.env.",
      0,
    );
  }
}

export type RawResponse = Record<string, unknown>;

export interface UploadResult {
  raw: RawResponse;
  sessionId: string | null;
  datasetId: string | null;
  filename: string;
  rowCount: number | null;
  columnCount: number | null;
  columns: string[];
}

export interface AskRequest {
  question: string;
  session_id: string | null;
  dataset_id: string | null;
}

export interface AskResult {
  raw: RawResponse;
  explanation: string | null;
  sql: string | null;
  data: Record<string, unknown>[] | null;
  chartRecommendation: unknown;
  sessionId: string | null;
}

export interface CleaningOptions {
  remove_duplicates: boolean;
  fill_numeric_missing: boolean;
  invalid_numeric_values: "keep" | "coerce" | "drop";
}

export interface CleaningPreview {
  session_id: string;
  dataset_id: string;
  filename: string;
  rows_before: number;
  rows_after: number;
  columns: string[];
  preview_rows: number;
  preview: Record<string, unknown>[];
  cleaning_report: Record<string, unknown>;
  message: string;
}

async function parseError(res: Response): Promise<never> {
  let message = `Request failed (${res.status})`;

  try {
    const body = await res.json();
    const detail = body?.detail ?? body?.message ?? body?.error;

    if (detail) {
      message =
        typeof detail === "string"
          ? detail
          : JSON.stringify(detail);
    }
  } catch {
    // Response body was not JSON.
  }

  throw new ApiError(message, res.status);
}

async function requestJson(
  url: string,
  init: RequestInit,
): Promise<RawResponse> {
  const res = await fetch(url, init);

  if (!res.ok) {
    await parseError(res);
  }

  return (await res.json()) as RawResponse;
}

function pick(obj: RawResponse, ...keys: string[]): unknown {
  for (const key of keys) {
    if (obj[key] !== undefined && obj[key] !== null) {
      return obj[key];
    }
  }

  const nested = obj["dataset"] ?? obj["data_info"];

  if (nested && typeof nested === "object") {
    const nestedObj = nested as RawResponse;

    for (const key of keys) {
      if (
        nestedObj[key] !== undefined &&
        nestedObj[key] !== null
      ) {
        return nestedObj[key];
      }
    }
  }

  return undefined;
}

function asString(value: unknown): string | null {
  return value === undefined || value === null
    ? null
    : String(value);
}

function asNumber(value: unknown): number | null {
  if (typeof value === "number" && Number.isFinite(value)) {
    return value;
  }

  if (
    typeof value === "string" &&
    value.trim() !== "" &&
    Number.isFinite(Number(value))
  ) {
    return Number(value);
  }

  return null;
}

// Upload CSV, XLSX, or XLS to the backend.
export async function uploadDataset(
  file: File,
  sessionId?: string | null,
): Promise<UploadResult> {
  ensureBase();

  const form = new FormData();
  form.append("file", file);

  if (sessionId) {
    form.append("session_id", sessionId);
  }

  const raw = await requestJson(`${BASE_URL}/upload`, {
    method: "POST",
    body: form,
  });

  const columnValue = pick(raw, "columns", "column_names");

  const columns = Array.isArray(columnValue)
    ? columnValue.map((column) => {
        if (column && typeof column === "object") {
          const columnObject = column as Record<string, unknown>;
          return String(
            columnObject["name"] ?? JSON.stringify(column),
          );
        }

        return String(column);
      })
    : [];

  return {
    raw,
    sessionId: asString(pick(raw, "session_id")),
    datasetId: asString(pick(raw, "dataset_id")),
    filename:
      asString(pick(raw, "filename", "file_name")) ?? file.name,
    rowCount: asNumber(
      pick(raw, "row_count", "rows", "num_rows", "n_rows"),
    ),
    columnCount:
      asNumber(
        pick(
          raw,
          "column_count",
          "columns_count",
          "num_columns",
          "n_columns",
        ),
      ) ?? (columns.length || null),
    columns,
  };
}

// Ask a natural-language data analysis question.
export async function askQuestion(
  req: AskRequest,
): Promise<AskResult> {
  ensureBase();

  const raw = await requestJson(`${BASE_URL}/analysis/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(req),
  });

  const resultData = pick(raw, "data", "result", "results", "rows");

  return {
    raw,
    explanation: asString(
      pick(raw, "explanation", "answer", "summary", "insight"),
    ),
    sql: asString(pick(raw, "sql", "sql_query", "query")),
    data:
      Array.isArray(resultData) &&
      resultData.every(
        (row) => row !== null && typeof row === "object",
      )
        ? (resultData as Record<string, unknown>[])
        : null,
    chartRecommendation: pick(
      raw,
      "chart",
      "chart_recommendation",
      "chart_type",
      "visualization",
    ),
    sessionId: asString(pick(raw, "session_id")),
  };
}

// Request a chart image for an analysis question.
export async function fetchChartPng(
  req: AskRequest,
): Promise<string> {
  ensureBase();

  const res = await fetch(`${BASE_URL}/analysis/ask/chart`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "image/png",
    },
    body: JSON.stringify(req),
  });

  if (!res.ok) {
    await parseError(res);
  }

  const contentType = res.headers.get("content-type") ?? "";

  if (!contentType.includes("image")) {
    let message = "No chart is available for this question.";

    try {
      const body = await res.json();
      message = String(body?.detail ?? body?.message ?? message);
    } catch {
      // Response body was not JSON.
    }

    throw new ApiError(message, res.status);
  }

  return URL.createObjectURL(await res.blob());
}

// Generate a cleaning preview without modifying the stored dataset.
export async function previewCleaning(
  sessionId: string,
  datasetId: string,
  options: CleaningOptions,
  previewRows = 10,
): Promise<CleaningPreview> {
  ensureBase();

  const params = new URLSearchParams({
    session_id: sessionId,
    dataset_id: datasetId,
    remove_duplicates: String(options.remove_duplicates),
    fill_numeric_missing: String(options.fill_numeric_missing),
    invalid_numeric_values: options.invalid_numeric_values,
    preview_rows: String(previewRows),
  });

  const raw = await requestJson(
    `${BASE_URL}/clean/preview?${params.toString()}`,
    { method: "POST" },
  );

  return raw as unknown as CleaningPreview;
}

// Download the cleaned dataset as CSV or XLSX.
export async function downloadCleanedDataset(
  sessionId: string,
  datasetId: string,
  options: CleaningOptions,
  outputFormat: "csv" | "xlsx" = "csv",
): Promise<void> {
  ensureBase();

  const params = new URLSearchParams({
    session_id: sessionId,
    dataset_id: datasetId,
    remove_duplicates: String(options.remove_duplicates),
    fill_numeric_missing: String(options.fill_numeric_missing),
    invalid_numeric_values: options.invalid_numeric_values,
    output_format: outputFormat,
  });

  const res = await fetch(
    `${BASE_URL}/clean/download?${params.toString()}`,
    { method: "POST" },
  );

  if (!res.ok) {
    await parseError(res);
  }

  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = `cleaned_dataset.${outputFormat}`;
  document.body.appendChild(link);
  link.click();
  link.remove();

  // Release the object URL after the browser starts the download.
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export const apiBaseUrl = BASE_URL;
