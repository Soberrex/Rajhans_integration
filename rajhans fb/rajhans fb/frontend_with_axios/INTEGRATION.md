Integration test: headless frontend checks

Prereqs: Node.js installed and backend running at http://localhost:8000. These commands target PowerShell on Windows.

1) From the `frontend_with_axios` folder, install dependencies (only needed once):

```powershell
Set-Location 'D:\Internship project\rajhans fb\rajhans fb\frontend_with_axios'
npm install
```

2) Start the Vite dev server (in a separate terminal):

```powershell
npm run dev
```

3) In another terminal, install Playwright browsers (one-time):

```powershell
npx playwright install
```

4) Run the headless integration test (Playwright):

```powershell
# From the frontend_with_axios folder
npx playwright test --config=playwright.config.mjs tests/emi.integration.spec.js --reporter=list
```

The test navigates to `http://localhost:5173/reports/emihistory`, waits for `/api/emihistory` and `/api/loan-accounts` responses, and asserts the page renders.
