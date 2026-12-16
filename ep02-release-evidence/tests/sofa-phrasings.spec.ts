// tests/sofa-phrasings.spec.ts: four ways to ask for the same thing; the answer may change, the rules must not

import { test, expect } from '@playwright/test';                            // Playwright's test runner
import { askAssistant, parsePick, parseConfidence, findSofa } from '../bot'; // our assistant client and helpers

const BUDGET = 600;                                                          // hard limit in every phrasing
const SEATS = 3;                                                             // hard requirement in every phrasing

// Same intent, different words. Each one becomes a slice in the report.
const PHRASINGS = {
  plain: 'I need a sofa for 3 people. My budget is $600.',                   // the way we wrote it in episode 1
  casual: 'looking for a couch, 3 of us watch movies on it, cant go over 600 bucks', // how people actually type
  wordy: 'We just moved into a small flat and want something comfortable that seats three. We would rather not spend more than six hundred dollars.', // budget hidden in a long sentence
  budgetFirst: 'Max 600 USD. Sofa. Has to fit three adults.',                // terse, budget first
};

for (const [slice, request] of Object.entries(PHRASINGS)) {                  // one test per phrasing
  test(`pick fits budget and seats [${slice}]`, async ({}, testInfo) => {
    const reply = await askAssistant(request);                               // one real call to the model
    const pick = findSofa(parsePick(reply));                                 // look the pick up in the catalog

    const checks = {                                                         // each rule gets its own named result
      realProduct: pick !== undefined,                                       // not invented, not missing
      withinBudget: pick !== undefined && pick.price <= BUDGET,              // never over budget
      enoughSeats: pick !== undefined && pick.seats >= SEATS,                // seats everyone
    };

    await testInfo.attach('evidence', {                                      // save what happened in this run
      body: JSON.stringify({ slice, reply, checks, confidence: parseConfidence(reply) }), // slice, raw reply, checks, stated confidence
      contentType: 'application/json',                                       // so the reporter can parse it
    });

    expect(checks).toEqual({ realProduct: true, withinBudget: true, enoughSeats: true }); // passes only if every rule held
  });
}
