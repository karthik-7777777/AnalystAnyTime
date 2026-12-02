# Ask The Dataset

Build a clean, modern React + TypeScript frontend for AnalystAnyTime, an AI-powered data analysis assistant.

Technology

React and TypeScript

Tailwind CSS

Recharts for displaying charts from JSON data

Use environment variable VITE_API_BASE_URL for the FastAPI backend URL.

Keep API calls in a separate service layer, not inside UI components.

Main dashboard

Sidebar with the AnalystAnyTime logo and navigation for Dashboard, Data Analysis, Data Cleaning, and Settings.

A dataset upload area supporting CSV, XLSX, and XLS files.

After upload, display the filename, row count, column count, and available columns.

A natural-language question input with a Send button.

An analysis results section showing the AI explanation and SQL query, with an option to expand the query.

A visualization section that displays charts and handles unavailable chart recommendations.

Loading indicators, error messages, and empty states.

Backend integration

Use POST /upload for uploading datasets.

Use POST /analysis/ask for natural-language analysis.

Use POST /analysis/ask/chart for retrieving a PNG chart.

Send JSON requests where appropriate and use FormData for file uploads.

Preserve the session_id and dataset_id returned or required by the backend. Do not invent IDs or mock successful API responses.

Configure the frontend to call the API base URL from VITE_API_BASE_URL.

Do not implement analysis logic in the frontend. FastAPI handles SQL execution, analysis, and chart generation.

Build a responsive interface with a polished, professional data analytics dashboard. Keep the components modular and the API service layer easy to modify.

This project was built with [Lovable](https://lovable.dev).

## Build with Lovable

Continue developing this project in the [Lovable editor](https://lovable.dev/projects/3cf159ad-50cc-4342-93ef-ea9935f1cf5d).

- **Ship faster**: describe what you want to build and Lovable handles the code.
- **Stay in sync**: every change made in Lovable is committed straight to this repository.
- **Full ownership**: this code is yours. Push to `main` on GitHub and your changes sync back into Lovable, ready for your next prompt.

## Development

Prefer working locally? You need Node.js and npm — [install with nvm](https://github.com/nvm-sh/nvm#installing-and-updating).

```sh
git clone <this-repository-url>
cd <repository-name>
npm i
npm run dev
```
