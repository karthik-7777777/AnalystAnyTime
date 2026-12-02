import { useEffect, useRef, useState } from "react";
import { Activity, BarChart3, Code2, Image as ImageIcon, Send } from "lucide-react";
import { fetchChartPng } from "@/services/api";
import { useSession, type AnalysisTurn } from "@/lib/session";
import { ErrorBox } from "./ui-kit";
import { DataChart } from "./DataChart";
import { Button } from "./ui/button";
import {
  Conversation,
  ConversationContent,
  ConversationEmptyState,
  ConversationScrollButton,
} from "./ai-elements/conversation";
import { Message, MessageContent, MessageResponse } from "./ai-elements/message";
import {
  PromptInput,
  PromptInputTextarea,
  PromptInputFooter,
  PromptInputSubmit,
} from "./ai-elements/prompt-input";
import { Shimmer } from "./ai-elements/shimmer";

export function AnalysisWorkspace() {
  const { turns, analyzing, ask } = useSession();
  const [question, setQuestion] = useState("");
  const textarea = useRef<HTMLTextAreaElement>(null);
  useEffect(() => {
    if (!analyzing) textarea.current?.focus();
  }, [analyzing]);
  async function submit() {
    if (!question.trim() || analyzing) return;
    const text = question;
    setQuestion("");
    await ask(text);
  }
  return (
    <div className="flex min-h-[480px] flex-col rounded-lg border border-border bg-card shadow-card">
      <Conversation className="h-[min(55vh,640px)] min-h-[280px] flex-none">
        <ConversationContent>
          {turns.length === 0 && (
            <ConversationEmptyState>
              <div className="grid h-12 w-12 place-items-center rounded-lg bg-secondary text-primary">
                <Activity className="h-7 w-7" />
              </div>
              <h2 className="font-display text-lg font-semibold">Ask about your dataset</h2>
              <div className="mt-3 flex flex-wrap justify-center gap-2">
                {["Show the top 10 records", "Compare values by category"].map((text) => (
                  <Button
                    key={text}
                    variant="outline"
                    className="h-auto whitespace-normal text-left"
                    onClick={() => {
                      setQuestion(text);
                      textarea.current?.focus();
                    }}
                  >
                    {text}
                  </Button>
                ))}
              </div>
            </ConversationEmptyState>
          )}
          {turns.map((turn, index) => (
            <div key={index} className="space-y-5">
              <Message from="user">
                <MessageContent className="group-[.is-user]:bg-primary group-[.is-user]:text-primary-foreground">
                  <p className="whitespace-pre-wrap break-words">{turn.question}</p>
                </MessageContent>
              </Message>
              <Message from="assistant" className="max-w-full">
                <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
                  <Activity className="h-4 w-4 text-primary" /> AnalystAnyTime
                </div>
                <MessageContent className="w-full overflow-visible">
                  {turn.error ? (
                    <div className="space-y-2">
                      <ErrorBox message={turn.error} />
                      <Button
                        variant="ghost"
                        size="sm"
                        disabled={analyzing}
                        onClick={() => void ask(turn.question)}
                      >
                        Retry question
                      </Button>
                    </div>
                  ) : turn.result ? (
                    <AnalysisResponse turn={turn} />
                  ) : (
                    <div role="status">
                      <Shimmer>Analyzing your dataset…</Shimmer>
                    </div>
                  )}
                </MessageContent>
              </Message>
            </div>
          ))}
        </ConversationContent>
        <ConversationScrollButton aria-label="Scroll to latest message" />
      </Conversation>
      <div className="border-t border-border p-3">
        <PromptInput onSubmit={submit}>
          <PromptInputTextarea
            ref={textarea}
            aria-label="Ask a question"
            placeholder="Ask a question about your dataset…"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={analyzing}
          />
          <PromptInputFooter className="justify-end">
            <PromptInputSubmit
              aria-label="Send"
              title="Send"
              status={analyzing ? "submitted" : "ready"}
              disabled={analyzing || !question.trim()}
            >
              {!analyzing && <Send className="h-4 w-4" />}
            </PromptInputSubmit>
          </PromptInputFooter>
        </PromptInput>
      </div>
    </div>
  );
}

function AnalysisResponse({ turn }: { turn: AnalysisTurn }) {
  const [png, setPng] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  useEffect(
    () => () => {
      if (png) URL.revokeObjectURL(png);
    },
    [png],
  );
  const mounted = useRef(true);
  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
    };
  }, []);
  const result = turn.result;
  if (!result) return null;
  const recommendation = result.chartRecommendation;
  const chartRecommended =
    recommendation === true ||
    (typeof recommendation === "string" &&
      recommendation.trim().length > 0 &&
      !/^(none|null|false|unavailable|no chart|not recommended)$/i.test(recommendation.trim())) ||
    (typeof recommendation === "object" && recommendation !== null);
  async function loadChart() {
    if (loading) return;
    setLoading(true);
    setError(null);
    try {
      const image = await fetchChartPng(turn.request);
      if (mounted.current) setPng(image);
      else URL.revokeObjectURL(image);
    } catch (cause) {
      if (mounted.current) setError(cause instanceof Error ? cause.message : "Chart unavailable");
    } finally {
      if (mounted.current) setLoading(false);
    }
  }
  return (
    <div className="min-w-0 space-y-4">
      <MessageResponse>{result.explanation ?? "No explanation returned."}</MessageResponse>
      {result.sql && (
        <details className="rounded-md border border-border">
          <summary className="flex cursor-pointer items-center gap-2 px-3 py-2 text-xs font-medium text-muted-foreground">
            <Code2 className="h-4 w-4" /> SQL query
          </summary>
          <pre className="max-h-64 overflow-auto border-t border-border bg-code px-3 py-3 font-mono text-xs text-code-foreground">
            {result.sql}
          </pre>
        </details>
      )}
      {result.data && result.data.length > 0 && (
        <>
          <details className="rounded-md border border-border">
            <summary className="cursor-pointer px-3 py-2 text-xs font-medium text-muted-foreground">
              Analysis results · {result.data.length} records
            </summary>
            <div className="max-h-72 overflow-auto border-t border-border">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr>
                    {Object.keys(result.data[0] ?? {}).map((column) => (
                      <th key={column} className="whitespace-nowrap bg-muted px-3 py-2 font-medium">
                        {column}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {result.data.map((row, i) => (
                    <tr key={i} className="border-t border-border">
                      {Object.keys(result.data?.[0] ?? {}).map((column) => (
                        <td key={column} className="max-w-64 break-words px-3 py-2">
                          {typeof row[column] === "object"
                            ? JSON.stringify(row[column])
                            : String(row[column] ?? "—")}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
          <DataChart
            data={result.data}
            type={typeof recommendation === "string" ? recommendation : undefined}
          />
        </>
      )}
      {chartRecommended && (
        <Button variant="outline" size="sm" disabled={loading} onClick={() => void loadChart()}>
          <ImageIcon /> {png ? "Refresh chart image" : "Generate chart image"}
        </Button>
      )}
      {loading && (
        <div role="status">
          <Shimmer>Generating chart…</Shimmer>
        </div>
      )}
      {error && <ErrorBox message={error} />}
      {png && (
        <img
          src={png}
          alt={`Chart for: ${turn.question}`}
          className="max-h-[480px] max-w-full rounded-md border border-border object-contain"
        />
      )}
      {!chartRecommended && !result.data && (
        <p className="flex items-center gap-2 text-xs text-muted-foreground">
          <BarChart3 className="h-4 w-4" /> No chart recommended.
        </p>
      )}
    </div>
  );
}
