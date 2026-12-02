import { createFileRoute } from "@tanstack/react-router";
import { WorkflowPage } from "@/components/WorkflowPage";
export const Route = createFileRoute("/analysis")({
  head: () => ({
    meta: [
      { title: "Data Analysis — AnalystAnyTime" },
      {
        name: "description",
        content: "Upload a dataset and explore it with questions, AI answers, SQL, and charts.",
      },
      { property: "og:title", content: "Data Analysis — AnalystAnyTime" },
      {
        property: "og:description",
        content: "A session-based conversation about your dataset with SQL and charts.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: () => <WorkflowPage mode="analysis" />,
});
