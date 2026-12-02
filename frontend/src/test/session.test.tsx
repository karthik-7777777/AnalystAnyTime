import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { SessionProvider, useSession } from "@/lib/session";
import { askQuestion, uploadDataset } from "@/services/api";
vi.mock("@/services/api", () => ({ askQuestion: vi.fn(), uploadDataset: vi.fn() }));
const uploaded = {
  raw: {},
  sessionId: "server-session",
  datasetId: "server-dataset",
  filename: "sales.csv",
  rowCount: 2,
  columnCount: 2,
  columns: ["category", "value"],
};
const answer = {
  raw: {},
  explanation: "Backend answer",
  sql: "SELECT * FROM data",
  data: null,
  chartRecommendation: false,
  sessionId: "updated-session",
};
const file = new File(["category,value\nA,12"], "sales.csv");
beforeEach(() => {
  vi.resetAllMocks();
  vi.mocked(uploadDataset).mockResolvedValue(uploaded);
  vi.mocked(askQuestion).mockResolvedValue(answer);
});
describe("Active dataset workflow", () => {
  it("requires an uploaded analysis dataset before asking questions", async () => {
    const { result } = renderHook(useSession, { wrapper: SessionProvider });
    await act(() => result.current.ask("Show the top 10 records"));
    expect(askQuestion).not.toHaveBeenCalled();
    await act(() => result.current.upload(file, "cleaning"));
    await act(() => result.current.ask("Show the top 10 records"));
    expect(askQuestion).not.toHaveBeenCalled();
  });
  it("preserves backend IDs with every question and chart request history", async () => {
    const { result } = renderHook(useSession, { wrapper: SessionProvider });
    await act(() => result.current.upload(file, "analysis"));
    expect(uploadDataset).toHaveBeenCalledWith(file, null);
    await act(() => result.current.ask("Show the top 10 records"));
    expect(askQuestion).toHaveBeenNthCalledWith(1, {
      question: "Show the top 10 records",
      session_id: "server-session",
      dataset_id: "server-dataset",
    });
    expect(result.current.turns[0]?.request.session_id).toBe("updated-session");
    await act(() => result.current.ask("Compare values by category"));
    expect(askQuestion).toHaveBeenNthCalledWith(2, {
      question: "Compare values by category",
      session_id: "updated-session",
      dataset_id: "server-dataset",
    });
    expect(result.current.turns).toHaveLength(2);
  });
  it("clears dataset, mode, IDs, and conversation when starting another dataset", async () => {
    const { result } = renderHook(useSession, { wrapper: SessionProvider });
    await act(() => result.current.upload(file, "analysis"));
    await act(() => result.current.ask("Show the top 10 records"));
    act(() => result.current.reset());
    expect(result.current.dataset).toBeNull();
    expect(result.current.mode).toBeNull();
    expect(result.current.sessionId).toBeNull();
    expect(result.current.turns).toEqual([]);
  });
  it("discards an in-flight answer after starting another dataset", async () => {
    const { result } = renderHook(useSession, { wrapper: SessionProvider });
    await act(() => result.current.upload(file, "analysis"));
    let complete: ((value: typeof answer) => void) | undefined;
    vi.mocked(askQuestion).mockImplementation(
      () =>
        new Promise((resolve) => {
          complete = resolve;
        }),
    );
    let pending: Promise<void> | undefined;
    act(() => {
      pending = result.current.ask("Show the top 10 records");
    });
    await waitFor(() => expect(result.current.analyzing).toBe(true));
    act(() => result.current.reset());
    await act(async () => {
      complete?.(answer);
      await pending;
    });
    expect(result.current.turns).toEqual([]);
    expect(result.current.sessionId).toBeNull();
  });
  it("retains failed questions and clears loading without fabricating an answer", async () => {
    const { result } = renderHook(useSession, { wrapper: SessionProvider });
    await act(() => result.current.upload(file, "analysis"));
    vi.mocked(askQuestion).mockRejectedValue(new Error("Dataset expired"));
    await act(() => result.current.ask("Show the top 10 records"));
    expect(result.current.turns[0]?.error).toBe("Dataset expired");
    expect(result.current.turns[0]?.result).toBeUndefined();
    expect(result.current.analyzing).toBe(false);
  });
});
