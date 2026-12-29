import { test, expect } from "@playwright/test";

test("authenticated user sees market overview", async ({ page }) => {
  await page.goto("/dashboard");
  await expect(page.getByRole("heading", { name: "Market Overview" })).toBeVisible();
  await expect(page.getByText("price rows across the Gold layer")).toBeVisible();
});

test("navigates to stock detail and renders chart", async ({ page }) => {
  await page.goto("/stocks/AAPL");
  await expect(page.getByRole("heading", { name: "AAPL" })).toBeVisible();
  await expect(page.getByText("Price (1Y)")).toBeVisible();
});

test("runs a backtest and shows results table", async ({ page }) => {
  await page.goto("/backtesting");
  await page.getByRole("button", { name: "Run MA Crossover" }).click();
  await expect(page.getByRole("cell", { name: "AAPL" })).toBeVisible({ timeout: 30_000 });
  await expect(page.getByText("Total Return")).toBeVisible();
});
