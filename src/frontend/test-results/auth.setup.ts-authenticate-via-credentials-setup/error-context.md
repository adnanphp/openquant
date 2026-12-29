# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: auth.setup.ts >> authenticate via credentials
- Location: e2e/auth.setup.ts:5:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('heading', { name: 'Market Overview' })
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('heading', { name: 'Market Overview' }) with timeout 5000ms
  - waiting for getByRole('heading', { name: 'Market Overview' })

```

```yaml
- alert
- complementary:
  - link "OpenQuant":
    - /url: /dashboard
  - navigation:
    - link "Dashboard":
      - /url: /dashboard
    - link "Stocks":
      - /url: /stocks
    - link "Backtesting":
      - /url: /backtesting
  - button "Sign out"
- main:
  - paragraph: "Failed to load: Error: 500 Internal Server Error"
```

# Test source

```ts
  1  | import { test as setup, expect } from "@playwright/test";
  2  | 
  3  | const authFile = "playwright/.auth/user.json";
  4  | 
  5  | setup("authenticate via credentials", async ({ page }) => {
  6  |   await page.goto("/login");
  7  |   await page.getByPlaceholder("Username").fill("test");
  8  |   await page.getByPlaceholder("Password").fill("testpass123");
  9  |   await page.getByRole("button", { name: "Sign in" }).click();
  10 |   await page.waitForURL("/dashboard");
> 11 |   await expect(page.getByRole("heading", { name: "Market Overview" })).toBeVisible();
     |                                                                        ^ Error: expect(locator).toBeVisible() failed
  12 |   await page.context().storageState({ path: authFile });
  13 | });
  14 | 
```