import { test, expect } from "@playwright/test";
test.use({
  channel: process.env.PW_CHANNEL || "msedge",
  baseURL: "http://127.0.0.1:8061",
});
for (const width of [1440, 390])
  test("dashboard " + width, async ({ page }) => {
    test.setTimeout(60000);
    await page.setViewportSize({ width, height: 950 });
    const issues = [];
    page.on("pageerror", (e) => issues.push(e.message));
    await page.goto("/");
    const click = (name) =>
      page.getByRole("button", { name, exact: true }).click();
    const chart = () =>
      expect(page.locator(".recharts-surface").first()).toBeVisible();
    const fits = async () =>
      expect(
        await page.evaluate(() => document.documentElement.scrollWidth),
      ).toBeLessThanOrEqual(width);
    await chart();
    await fits();
    await page.screenshot({
      path: "../reports/overview-" + width + ".png",
      fullPage: true,
    });
    await click("Lap predictor");
    await page.getByLabel("Lap", { exact: true }).fill("51");
    await click("Predict lap →");
    await expect(page.locator("input:invalid")).toHaveCount(1);
    await page.getByLabel("Lap", { exact: true }).fill("15");
    await click("Predict lap →");
    await expect(page.getByText(/expected pace/)).toBeVisible();
    await fits();
    await click("Tyre intelligence");
    await expect(page.locator(".recharts-line-curve").first()).toBeVisible();
    await fits();
    await click("Strategy");
    await click("Compare strategies →");
    await chart();
    await fits();
    await click("Race analytics");
    await chart();
    await fits();
    await page.getByLabel("Season").selectOption("2023");
    await click("Model lab");
    await chart();
    await fits();
    expect(issues).toEqual([]);
  });
test("loading and recovery", async ({ page }) => {
  await page.route("**/api/model/metrics", async (r) => {
    await new Promise((resolve) => setTimeout(resolve, 900));
    await r.fulfill({ status: 503, json: { detail: "Unavailable" } });
  });
  await page.goto("/");
  await expect(page.getByText(/Loading race/)).toBeVisible();
  await expect(page.getByText("Retry")).toBeVisible();
  await page.unrouteAll();
  await page.getByText("Retry").click();
  await expect(page.getByText("MODEL READY")).toBeVisible();
});
