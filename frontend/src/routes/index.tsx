import { createFileRoute, Link } from "@tanstack/react-router";
import { ArrowRight, Brush, LineChart } from "lucide-react";
import { PageHeader } from "@/components/PageHeader";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Choose a Workflow — AnalystAnyTime" },
      {
        name: "description",
        content: "Choose data cleaning or AI-powered data analysis for your dataset.",
      },
      { property: "og:title", content: "Choose a Workflow — AnalystAnyTime" },
      {
        property: "og:description",
        content: "Clean your dataset or explore it through an analysis conversation.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Home,
});
function Home() {
  const modes = [
    {
      to: "/cleaning",
      title: "Data Cleaning",
      description: "Upload a dataset and receive a cleaned file to download.",
      icon: Brush,
    },
    {
      to: "/analysis",
      title: "Data Analysis",
      description: "Explore your dataset with AI answers, SQL queries, and charts.",
      icon: LineChart,
    },
  ] as const;
  return (
    <>
      <PageHeader
        title="Choose your workflow"
        subtitle="What would you like to do with your data?"
      />
      <div className="grid max-w-4xl gap-6 md:grid-cols-2">
        {modes.map(({ to, title, description, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className="group flex min-h-64 flex-col items-start rounded-lg border border-border bg-card p-6 shadow-card transition-colors hover:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            <div className="mb-6 rounded-lg bg-secondary p-3 text-primary">
              <Icon className="h-7 w-7" />
            </div>
            <h2 className="font-display text-xl font-semibold">{title}</h2>
            <p className="mt-3 mb-6 text-sm leading-relaxed text-muted-foreground">{description}</p>
            <span className="mt-auto flex items-center gap-2 text-sm font-medium text-primary">
              Choose {title.toLowerCase()}{" "}
              <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
            </span>
          </Link>
        ))}
      </div>
    </>
  );
}
