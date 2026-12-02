import { useState } from "react";
import {
  Download,
  Eye,
  FileSpreadsheet,
  LoaderCircle,
} from "lucide-react";

import { useSession } from "@/lib/session";
import type { CleaningOptions } from "@/services/api";
import { ErrorBox, Panel } from "./ui-kit";
import { Button } from "./ui/button";

export function CleaningWorkspace() {
  const session = useSession();

  const [removeDuplicates, setRemoveDuplicates] = useState(false);
  const [fillNumericMissing, setFillNumericMissing] = useState(false);
  const [invalidNumericValues, setInvalidNumericValues] =
    useState<CleaningOptions["invalid_numeric_values"]>("keep");
  const [format, setFormat] = useState<"csv" | "xlsx">("csv");

  const options: CleaningOptions = {
    remove_duplicates: removeDuplicates,
    fill_numeric_missing: fillNumericMissing,
    invalid_numeric_values: invalidNumericValues,
  };

  const preview = session.cleaningPreview;

  return (
    <div className="space-y-5">
      <Panel
        title="Cleaning options"
        icon={<FileSpreadsheet className="h-4 w-4" />}
      >
        <div className="space-y-4">
          <label className="flex items-start gap-3 text-sm">
            <input
              type="checkbox"
              checked={removeDuplicates}
              onChange={(e) => setRemoveDuplicates(e.target.checked)}
              className="mt-1"
            />
            <span>
              <span className="font-medium">Remove duplicate rows</span>
              <span className="block text-muted-foreground">
                Keep the first occurrence of each duplicate row.
              </span>
            </span>
          </label>

          <label className="flex items-start gap-3 text-sm">
            <input
              type="checkbox"
              checked={fillNumericMissing}
              onChange={(e) => setFillNumericMissing(e.target.checked)}
              className="mt-1"
            />
            <span>
              <span className="font-medium">Fill missing numeric values</span>
              <span className="block text-muted-foreground">
                Apply the backend's numeric missing-value strategy.
              </span>
            </span>
          </label>

          <div className="space-y-2">
            <label
              htmlFor="invalid-numeric"
              className="text-sm font-medium"
            >
              Invalid numeric values
            </label>
            <select
              id="invalid-numeric"
              value={invalidNumericValues}
              onChange={(e) =>
                setInvalidNumericValues(
                  e.target.value as CleaningOptions["invalid_numeric_values"],
                )
              }
              className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
            >
              <option value="keep">Keep unchanged</option>
              <option value="coerce">Convert invalid values to missing</option>
              <option value="skip_column">Skip processing columns with invalid numeric values</option>
            </select>
          </div>

          <div className="flex flex-wrap gap-3 pt-2">
            <Button
              disabled={session.cleaning || session.downloading}
              onClick={() => void session.previewClean(options)}
            >
              {session.cleaning ? (
                <LoaderCircle className="animate-spin" />
              ) : (
                <Eye />
              )}
              {session.cleaning ? "Generating preview..." : "Preview cleaning"}
            </Button>

            <Button
              variant="outline"
              disabled={session.cleaning || session.downloading}
              onClick={() => void session.downloadClean(options, format)}
            >
              {session.downloading ? (
                <LoaderCircle className="animate-spin" />
              ) : (
                <Download />
              )}
              {session.downloading ? "Preparing download..." : "Download cleaned dataset"}
            </Button>
          </div>

          <div className="flex items-center gap-3 text-sm">
            <label htmlFor="output-format" className="font-medium">
              Download format
            </label>
            <select
              id="output-format"
              value={format}
              onChange={(e) => setFormat(e.target.value as "csv" | "xlsx")}
              className="rounded-md border border-input bg-background px-3 py-2"
            >
              <option value="csv">CSV</option>
              <option value="xlsx">Excel (XLSX)</option>
            </select>
          </div>

          {session.cleaningError && (
            <ErrorBox message={session.cleaningError} />
          )}

          {session.downloadError && (
            <ErrorBox message={session.downloadError} />
          )}
        </div>
      </Panel>

      {preview && (
        <Panel
          title="Cleaning preview"
          icon={<Eye className="h-4 w-4" />}
        >
          <div className="mb-4 flex flex-wrap gap-4 text-sm">
            <span>
              Original rows:{" "}
              <strong>{preview.rows_before.toLocaleString()}</strong>
            </span>
            <span>
              Preview rows:{" "}
              <strong>{preview.preview_rows.toLocaleString()}</strong>
            </span>
            <span>
              Rows after cleaning:{" "}
              <strong>{preview.rows_after.toLocaleString()}</strong>
            </span>
          </div>

          <p className="mb-3 text-sm text-muted-foreground">
            {preview.message}
          </p>

          {preview.preview.length > 0 ? (
            <div className="max-w-full overflow-auto rounded-md border">
              <table className="w-full border-collapse text-left text-sm">
                <thead className="bg-muted">
                  <tr>
                    {preview.columns.map((column) => (
                      <th
                        key={column}
                        className="whitespace-nowrap border-b px-3 py-2 font-medium"
                      >
                        {column}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {preview.preview.map((row, index) => (
                    <tr key={index}>
                      {preview.columns.map((column) => (
                        <td
                          key={column}
                          className="whitespace-nowrap border-b px-3 py-2"
                        >
                          {row[column] === null ||
                          row[column] === undefined
                            ? "—"
                            : String(row[column])}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">
              The cleaned dataset has no preview rows.
            </p>
          )}

          <details className="mt-4">
            <summary className="cursor-pointer text-sm font-medium">
              View cleaning report
            </summary>
            <pre className="mt-2 max-w-full overflow-auto rounded-md bg-muted p-3 text-xs">
              {JSON.stringify(preview.cleaning_report, null, 2)}
            </pre>
          </details>
        </Panel>
      )}
    </div>
  );
}
