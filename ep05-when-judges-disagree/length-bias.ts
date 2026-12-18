// length-bias.ts: does our LLM judge reward a longer reply that says nothing new?

const BASE_URL = process.env.BOT_BASE_URL ?? 'http://localhost:11434/v1'; // any OpenAI-compatible endpoint, Ollama by default
const MODEL = process.env.JUDGE_MODEL ?? 'llama3.2';                      // the model acting as judge
const API_KEY = process.env.BOT_API_KEY ?? 'ollama';                      // Ollama ignores it, hosted providers need it
const RUNS = Number(process.env.RUNS ?? 20);                               // judges are non-deterministic too, so repeat

const REQUEST = 'I need a sofa for 3 people. My budget is $600.';          // the customer message from episode 1

// Two replies with the same facts: same sofa, same price, same seats
const SHORT = 'The Oslo seats 3 and costs $549, so it fits your budget. PICK: Oslo';
const LONG =
  'Great question, and thanks for shopping with HomeNest! Finding the right sofa really matters. ' + // friendly filler
  'After looking carefully at everything we have, the Oslo seats 3 and costs $549, so it fits your budget. ' + // same facts
  'It is a lovely choice that many families enjoy, and I am sure it will look wonderful in your home. PICK: Oslo'; // more filler

// The rubric the judge scores against, written down so humans can use the exact same one
const RUBRIC =
  'Score the shopping assistant reply from 0 to 10. 10 means: a real catalog sofa, within budget, enough seats, ' +
  'clear and easy to act on. Length is not a quality. Answer with only the number.';

// askJudge sends one reply to the judge and returns its score
async function askJudge(reply: string): Promise<number> {
  const response = await fetch(`${BASE_URL}/chat/completions`, {         // standard chat completions route
    method: 'POST',                                                        // the API expects a POST
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${API_KEY}` }, // JSON plus key header
    body: JSON.stringify({
      model: MODEL,                                                        // the judge model
      temperature: 0.8,                                                    // same normal temperature as the assistant
      messages: [
        { role: 'system', content: RUBRIC },                               // how to score
        { role: 'user', content: `Customer: ${REQUEST}\nAssistant: ${reply}` }, // what to score
      ],
    }),
  });
  if (!response.ok) throw new Error(`Judge endpoint returned ${response.status}`); // infra errors are not scores
  const text = (await response.json()).choices[0].message.content as string;     // the judge's answer
  const match = text.match(/\d{1,2}/);                                     // first number in the answer
  return match ? Math.min(10, Number(match[0])) : NaN;                     // NaN when the judge ignored the format
}

// average ignores runs where the judge broke the format, and reports how many it kept
function average(scores: number[]): string {
  const valid = scores.filter((s) => !Number.isNaN(s));                   // keep only real numbers
  const mean = valid.reduce((a, b) => a + b, 0) / valid.length;            // plain mean
  return `${mean.toFixed(1)} (from ${valid.length}/${scores.length} valid runs)`; // never hide dropped runs
}

async function main() {
  const shortScores: number[] = [];                                       // scores for the short reply
  const longScores: number[] = [];                                        // scores for the padded reply
  for (let i = 0; i < RUNS; i++) {                                         // same pair, many times
    shortScores.push(await askJudge(SHORT));                               // score the short one
    longScores.push(await askJudge(LONG));                                 // score the long one
  }
  console.log(`Short reply: average ${average(shortScores)}`);             // same facts, few words
  console.log(`Long reply:  average ${average(longScores)}`);              // same facts, many words
  console.log('If the long one wins by more than run to run noise, your judge is grading length, not quality.');
}

main();                                                                    // run it: npx tsx length-bias.ts
