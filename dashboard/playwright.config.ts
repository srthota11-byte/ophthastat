import { defineConfig } from "@playwright/test";

/**
 * Checks the production build in Chromium at five screen sizes. Run `npm run build:release` first.
 * With SITE_URL set to a published address (ending in "/"), the same checks run there instead.
 */
const LOCAL = "http://127.0.0.1:4173/";
const SITE = process.env.SITE_URL ?? LOCAL;
const SIZES = { desktop: [1440, 900], laptop: [1024, 768], tablet: [768, 1024], phone: [390, 844], small: [360, 740] } as const;

export default defineConfig({
  testDir: "e2e",
  fullyParallel: true,
  forbidOnly: true,
  reporter: "list",
  use: { baseURL: SITE, trace: "off", contextOptions: { reducedMotion: "reduce" } },
  webServer: SITE === LOCAL ? { command: "npm run preview -- --strictPort", url: LOCAL, reuseExistingServer: false } : undefined,
  projects: Object.entries(SIZES).map(([name, [width, height]]) => ({
    name,
    use: { viewport: { width, height }, isMobile: width < 700, hasTouch: width < 1000 },
  })),
});
