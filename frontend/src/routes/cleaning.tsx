import { createFileRoute } from "@tanstack/react-router";
import { WorkflowPage } from "@/components/WorkflowPage";
export const Route = createFileRoute("/cleaning")({
  head: () => ({
    meta: [
      { title: "Data Cleaning — AnalystAnyTime" },
      {
        name: "description",
        content: "Upload a dataset for the AnalystAnyTime data cleaning workflow.",
      },
      { property: "og:title", content: "Data Cleaning — AnalystAnyTime" },
      { property: "og:description", content: "Dataset upload and backend cleaning status." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: () => <WorkflowPage mode="cleaning" />,
});
