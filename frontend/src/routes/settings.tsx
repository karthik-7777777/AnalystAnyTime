import { createFileRoute, Link } from "@tanstack/react-router";
import { Settings, RotateCcw, Sun, Moon } from "lucide-react";
import { PageHeader } from "@/components/PageHeader";
import { Panel } from "@/components/ui-kit";
import { Button } from "@/components/ui/button";
import { useSession } from "@/lib/session";
import { useTheme, type Theme } from "@/lib/theme";
export const Route = createFileRoute("/settings")({
  head: () => ({
    meta: [
      { title: "Settings — AnalystAnyTime" },
      { name: "description", content: "Manage your active AnalystAnyTime workspace." },
      { property: "og:title", content: "Settings — AnalystAnyTime" },
      {
        property: "og:description",
        content: "Manage the active dataset and start a new workflow.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Page,
});
function Page() {
  const { dataset, reset } = useSession();
  const { theme, setTheme } = useTheme();
  return (
    <>
      <PageHeader title="Settings" subtitle="Current workspace" />
      <div className="space-y-6">
        <Panel title="Appearance" icon={<Sun className="h-4 w-4" />}>
          <p className="mb-4 text-sm text-muted-foreground">
            Choose how AnalystAnyTime looks. Your choice is remembered on this device.
          </p>
          <div className="flex gap-2" role="radiogroup" aria-label="Theme">
            {(
              [
                { value: "light" as Theme, label: "Light mode", icon: Sun },
                { value: "dark" as Theme, label: "Dark mode", icon: Moon },
              ]
            ).map(({ value, label, icon: Icon }) => (
              <button
                key={value}
                type="button"
                role="radio"
                aria-checked={theme === value}
                onClick={() => setTheme(value)}
                className={`inline-flex items-center gap-2 rounded-md border px-4 py-2 text-sm font-medium transition-colors ${
                  theme === value
                    ? "border-primary bg-primary text-primary-foreground"
                    : "border-input bg-background text-foreground hover:bg-accent"
                }`}
              >
                <Icon className="h-4 w-4" />
                {label}
              </button>
            ))}
          </div>
        </Panel>
        <Panel title="Workspace" icon={<Settings className="h-4 w-4" />}>
          <p className="mb-5 break-all text-sm text-muted-foreground">
            {dataset ? `Active dataset: ${dataset.filename}` : "No active dataset"}
          </p>
          <Button asChild variant="outline">
            <Link to="/" onClick={reset}>
              <RotateCcw /> Start a new workflow
            </Link>
          </Button>
        </Panel>
      </div>
    </>
  );
}
