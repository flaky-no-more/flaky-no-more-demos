// evidence-reporter.ts: turns many runs into release evidence, broken down by slice, instead of one green or red light

import { writeFileSync } from 'node:fs';                                           // to write the report files
import { createHash } from 'node:crypto';                                          // to fingerprint the prompt
import type { Reporter, TestCase, TestResult } from '@playwright/test/reporter';   // reporter types
import { SYSTEM_PROMPT } from './bot';                                             // the prompt version we are testing

const REQUIRED_PASS_RATE = Number(process.env.REQUIRED_PASS_RATE ?? 95);           // release gate: overall bar, in percent
const MIN_SLICE_RATE = Number(process.env.MIN_SLICE_RATE ?? 90);                   // release gate: no slice may fall below this

type Run = { slice: string; passed: boolean; reply: string; checks: Record<string, boolean>; confidence: number | null }; // one run

const pct = (n: number, d: number) => (d === 0 ? 0 : (n / d) * 100);               // safe percentage helper

class EvidenceReporter implements Reporter {
  private runs: Run[] = [];                                                        // every run, in order

  onTestEnd(_test: TestCase, result: TestResult) {                                 // called once per run
    const attachment = result.attachments.find((a) => a.name === 'evidence');      // the JSON the test attached
    if (!attachment?.body) return;                                                 // skip runs that crashed before attaching
    const data = JSON.parse(attachment.body.toString());                           // read it back
    this.runs.push({ ...data, passed: result.status === 'passed' });               // keep it with the final status
  }

  onEnd() {                                                                        // once, after all runs
    const total = this.runs.length;                                                // sample size
    if (total === 0) return;                                                       // nothing to report
    const passed = this.runs.filter((r) => r.passed).length;                       // runs where every rule held
    const overall = pct(passed, total);                                            // headline pass rate

    const slices: Record<string, { passed: number; total: number }> = {};          // pass counts per phrasing
    for (const run of this.runs) {                                                 // walk every run
      const s = (slices[run.slice] ??= { passed: 0, total: 0 });                   // create the slice the first time
      s.total += 1;                                                                // count the run
      if (run.passed) s.passed += 1;                                               // and the pass
    }

    const failuresByCheck: Record<string, number> = {};                            // how often each rule broke
    for (const run of this.runs) {                                                 // walk every run
      for (const [name, ok] of Object.entries(run.checks)) {                       // and every check in it
        if (!ok) failuresByCheck[name] = (failuresByCheck[name] ?? 0) + 1;         // count failures per rule
      }
    }

    const stated = this.runs.map((r) => r.confidence).filter((c): c is number => c !== null); // confidence the model claimed
    const avgStated = stated.length ? stated.reduce((a, b) => a + b, 0) / stated.length : null; // its average, if any

    const weakSlices = Object.entries(slices).filter(([, s]) => pct(s.passed, s.total) < MIN_SLICE_RATE); // slices under the floor
    const ready = overall >= REQUIRED_PASS_RATE && weakSlices.length === 0;        // both gates must pass
    const examples = this.runs.filter((r) => !r.passed).slice(0, 3);               // up to three failing replies, word for word
    const promptHash = createHash('sha256').update(SYSTEM_PROMPT).digest('hex').slice(0, 8); // short prompt fingerprint

    const lines = [                                                                // build the Markdown report line by line
      `# Release evidence: sofa recommendations`,
      ``,
      `- Date: ${new Date().toISOString()}`,                                       // when the evidence was collected
      `- Model: ${process.env.BOT_MODEL ?? 'llama3.2'}`,                           // which model answered
      `- Prompt version: ${promptHash}`,                                           // which prompt it ran with
      `- Runs: ${total}`,                                                          // sample size
      `- Passed: ${passed} (${overall.toFixed(1)}%)`,                              // the headline number
      `- Gate: overall >= ${REQUIRED_PASS_RATE}% and every slice >= ${MIN_SLICE_RATE}%`, // the bar agreed before running
      `- Decision: **${ready ? 'READY' : 'NOT READY'}**`,                          // what the numbers say
      ``,
      `## By phrasing`,
      ...Object.entries(slices).map(([name, s]) =>                                 // one line per slice
        `- ${name}: ${s.passed}/${s.total} (${pct(s.passed, s.total).toFixed(1)}%)${pct(s.passed, s.total) < MIN_SLICE_RATE ? '  <- below floor' : ''}`),
      ``,
      `## Failures by check`,
      ...Object.entries(failuresByCheck).map(([name, n]) => `- ${name}: ${n} of ${total} runs`), // which rule breaks most
      ``,
      `## What the model said vs what it did`,
      `- Average stated confidence: ${avgStated === null ? 'not given' : avgStated.toFixed(1) + '%'}`, // its own claim
      `- Observed pass rate: ${overall.toFixed(1)}%`,                              // what actually happened
      ``,
      `## Example failing replies`,
      ...examples.map((r, i) => `${i + 1}. [${r.slice}] "${r.reply.replace(/\n/g, ' ')}"`), // real text a reviewer can judge
    ];

    writeFileSync('evidence-report.md', lines.join('\n'));                         // human report
    writeFileSync('evidence.json', JSON.stringify({ passed, total, slices, avgStated }, null, 2)); // raw counts for episode 3
    console.log(`\nEvidence: ${passed}/${total} (${overall.toFixed(1)}%), ${ready ? 'READY' : 'NOT READY'}. See evidence-report.md`); // one line summary
  }
}

export default EvidenceReporter; // Playwright loads the default export
