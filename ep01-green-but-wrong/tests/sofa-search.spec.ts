// tests/sofa-search.spec.ts: three ways to test the same AI answer, from "looks fine" to "checks what matters"

import { test, expect } from '@playwright/test';              // Playwright's test runner, no browser needed here
import { askAssistant, parsePick, findSofa, CATALOG } from '../bot'; // our assistant client and helpers

const BUDGET = 600;                                            // the customer's hard limit, in dollars
const SEATS = 3;                                               // the customer's hard requirement
const REQUEST = `Hi! I need a sofa for 3 people in my living room. My budget is $${BUDGET}, tops.`; // the scenario

// Test 1: the kind of check a UI test usually makes. Something sofa-shaped showed up.
test('shows a sofa from the catalog', async () => {
  const reply = await askAssistant(REQUEST);                                       // one real call to the model
  const mentionsAny = CATALOG.some((s) => reply.toLowerCase().includes(s.name.toLowerCase())); // any catalog name at all?
  expect(mentionsAny, 'reply should mention at least one catalog sofa').toBe(true); // green as long as a sofa appears
});

// Test 2: the brittle fix. Pin one "golden" answer, even though two sofas are correct.
test('golden answer: picks Oslo', async () => {
  const reply = await askAssistant(REQUEST);                                       // same request
  expect(parsePick(reply), 'expected the golden pick').toBe('Oslo');              // fails every time it correctly picks Brook
});

// Test 3: decide what must always hold, and let the rest vary.
test('pick fits the budget and the seats', async () => {
  const reply = await askAssistant(REQUEST);                                       // same request
  const pick = findSofa(parsePick(reply));                                         // look the pick up in the real catalog

  expect(pick, 'pick must be a real catalog sofa').toBeDefined();                  // strict: no invented products
  expect(pick!.price, 'pick must fit the budget').toBeLessThanOrEqual(BUDGET);     // strict: never over budget
  expect(pick!.seats, 'pick must seat 3').toBeGreaterThanOrEqual(SEATS);           // strict: enough seats
  // Wording, tone and which valid sofa it picks are allowed to vary, so we do not assert on them
});
