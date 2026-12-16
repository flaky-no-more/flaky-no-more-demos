// pass-rate-reporter.ts: prints a pass rate per test instead of a single green or red light

import type { Reporter, TestCase, TestResult } from '@playwright/test/reporter'; // reporter types from Playwright

class PassRateReporter implements Reporter {
  private counts = new Map<string, { passed: number; total: number }>(); // per test title: how many runs passed out of how many

  onTestEnd(test: TestCase, result: TestResult) {                         // called once per run, including every repeat
    const entry = this.counts.get(test.title) ?? { passed: 0, total: 0 }; // start at zero the first time we see a test
    entry.total += 1;                                                     // count this run
    if (result.status === 'passed') entry.passed += 1;                    // count it as a pass only if it really passed
    this.counts.set(test.title, entry);                                   // save the updated numbers
  }

  onEnd() {                                                               // called once when the whole run finishes
    console.log('\nPass rate per test');                                  // a small header in the terminal
    for (const [title, { passed, total }] of this.counts) {               // one line per test
      const rate = ((passed / total) * 100).toFixed(1);                   // percentage with one decimal
      console.log(`  ${passed}/${total} passed (${rate}%)  ${title}`);    // e.g. 43/50 passed (86.0%)
    }
  }
}

export default PassRateReporter; // Playwright loads the default export
