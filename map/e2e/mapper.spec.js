import { expect, test } from "@playwright/test";

test("research home opens a policy map and its dossier", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "What should you investigate?" })).toBeVisible();
  await page.getByRole("button", { name: "Open policy map" }).first().click();
  await expect(page.getByRole("heading", { name: "Policy map" })).toBeVisible();
  await page.locator(".system-module").first().click();
  await expect(page.getByText("CIS module lifecycle")).toBeVisible();
});
