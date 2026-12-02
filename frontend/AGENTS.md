<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.
<!-- LOVABLE:END -->

- Keep FastAPI requests in src/services/api.ts; the frontend presents backend results without generating analysis or cleaning data.
- Keep active dataset, mode, and conversation in SessionProvider memory only; navigation preserves the session, while starting another dataset clears it.
- Use AI Elements for the transcript and composer, with the existing non-streaming FastAPI transport; do not replace that transport with gateway calls.
- Cleaning uses the FastAPI contract POST /clean/preview and POST /clean/download with options passed as query params (session_id, dataset_id, remove_duplicates, fill_numeric_missing, invalid_numeric_values, output_format); the frontend never cleans data itself.
