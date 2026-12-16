// playwright.config.ts: minimal config for API-only tests against an LLM

import { defineConfig } from '@playwright/test'; // typed config helper

export default defineConfig({
  testDir: './tests',                                        // where the specs live
  workers: 4,                                                // a few calls in parallel; lower it if your machine struggles
  timeout: 60_000,                                           // local models can be slow, give each call a minute
  reporter: [['dot'], ['./evidence-reporter.ts']],             // compact output plus the evidence report
});
