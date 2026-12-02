import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  Pie,
  PieChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
} from "recharts";

const COLORS: string[] = [
  "var(--chart-1)",
  "var(--chart-2)",
  "var(--chart-3)",
  "var(--chart-4)",
  "var(--chart-5)",
];

/** Renders JSON rows returned by the backend. Picks first non-numeric key as category. */
export function DataChart({
  data,
  type,
}: {
  data: Record<string, unknown>[];
  type?: string | undefined;
}) {
  const keys = Object.keys(data[0] ?? {});
  const isNum = (k: string) =>
    data.every(
      (r) =>
        r[k] === null ||
        typeof r[k] === "number" ||
        (typeof r[k] === "string" && r[k] !== "" && !isNaN(Number(r[k]))),
    );
  const numeric = keys.filter(isNum);
  const xKey = keys.find((k) => !numeric.includes(k)) ?? keys[0];
  const yKeys = numeric.filter((k) => k !== xKey).slice(0, 4);
  if (!xKey || yKeys.length === 0)
    return <p className="text-sm text-muted-foreground">Result data isn't chartable.</p>;
  const rows = data
    .slice(0, 50)
    .map((r) => ({ ...r, ...Object.fromEntries(yKeys.map((k) => [k, Number(r[k])])) }));
  const t = type?.toLowerCase() ?? "";
  const axis = { stroke: "var(--muted-foreground)", fontSize: 12 };

  return (
    <div className="h-80 w-full">
      <ResponsiveContainer>
        {t.includes("pie") ? (
          <PieChart>
            <Pie data={rows} dataKey={yKeys[0]!} nameKey={xKey} outerRadius={110} label>
              {rows.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]!} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        ) : t.includes("line") ? (
          <LineChart data={rows}>
            <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" />
            <XAxis dataKey={xKey} {...axis} />
            <YAxis {...axis} />
            <Tooltip />
            <Legend />
            {yKeys.map((k, i) => (
              <Line key={k} dataKey={k} stroke={COLORS[i]!} strokeWidth={2} dot={false} />
            ))}
          </LineChart>
        ) : (
          <BarChart data={rows}>
            <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" />
            <XAxis dataKey={xKey} {...axis} />
            <YAxis {...axis} />
            <Tooltip />
            <Legend />
            {yKeys.map((k, i) => (
              <Bar key={k} dataKey={k} fill={COLORS[i]!} radius={[4, 4, 0, 0]} />
            ))}
          </BarChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}
