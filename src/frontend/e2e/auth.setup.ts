import { test as setup, expect } from "@playwright/test";

const authFile = "playwright/.auth/user.json";

setup("authenticate via credentials", async ({ page }) => {
  await page.goto("/login");
  await page.getByPlaceholder("Username").fill("test");
  await page.getByPlaceholder("Password").fill("testpass123");
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.waitForURL("/dashboard");
  await expect(page.getByRole("heading", { name: "Market Overview" })).toBeVisible();
  await page.context().storageState({ path: authFile });
});
