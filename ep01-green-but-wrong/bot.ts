// bot.ts: a tiny shopping assistant for a made-up furniture store, talking to any OpenAI-compatible endpoint

const BASE_URL = process.env.BOT_BASE_URL ?? 'http://localhost:11434/v1'; // where the model lives; Ollama's default address
const MODEL = process.env.BOT_MODEL ?? 'llama3.2';                         // which model to ask; any local or hosted model works
const API_KEY = process.env.BOT_API_KEY ?? 'ollama';                       // Ollama ignores the key, hosted providers need a real one

// The catalog is the ground truth our tests check against
export const CATALOG = [
  { name: 'Oslo', seats: 3, price: 549 },   // fits a $600 budget and 3 seats
  { name: 'Brook', seats: 3, price: 589 },  // also fits, so there are two correct answers
  { name: 'Milano', seats: 3, price: 1290 }, // right size, way over budget
  { name: 'Nova', seats: 5, price: 899 },   // corner sofa, over budget
  { name: 'Pip', seats: 2, price: 399 },    // cheap, but only 2 seats
] as const;

// The system prompt is the "product": catalog plus one structured line we can assert on
export const SYSTEM_PROMPT =
  'You are the shopping assistant for HomeNest, a furniture store. Only recommend sofas from this catalog: ' +
  CATALOG.map((s) => `${s.name} (${s.seats} seats, $${s.price})`).join('; ') + '. ' + // the catalog, written out
  'Be friendly and brief. End your reply with two lines exactly like this: ' +
  '"PICK: <sofa name>" and "CONFIDENCE: <0-100>", where confidence is how sure you are the pick fits the customer.';

// askAssistant sends one customer message and returns the reply text
export async function askAssistant(customerMessage: string): Promise<string> {
  const response = await fetch(`${BASE_URL}/chat/completions`, {      // standard chat completions route
    method: 'POST',                                                     // the API expects a POST
    headers: {
      'Content-Type': 'application/json',                               // we send JSON
      Authorization: `Bearer ${API_KEY}`,                               // key header, harmless for Ollama
    },
    body: JSON.stringify({
      model: MODEL,                                                     // the model under test
      temperature: 0.8,                                                 // a normal, non-zero temperature, like most real assistants
      messages: [
        { role: 'system', content: SYSTEM_PROMPT },                     // the store's rules and catalog
        { role: 'user', content: customerMessage },                     // what the customer wrote
      ],
    }),
  });
  if (!response.ok) {                                                   // fail loudly if the endpoint is down or misconfigured
    throw new Error(`Assistant endpoint returned ${response.status}`);  // so infra errors never look like quality failures
  }
  const data = await response.json();                                   // parse the JSON body
  return data.choices[0].message.content as string;                     // the reply text lives here in the OpenAI format
}

// parsePick reads the "PICK:" line and returns the sofa name, or null if the model skipped it
export function parsePick(reply: string): string | null {
  const match = reply.match(/PICK:\s*\**\s*([A-Za-z]+)/i);              // tolerate bold markdown and extra spaces
  return match ? match[1] : null;                                       // just the name, e.g. "Oslo"
}

// parseConfidence reads the "CONFIDENCE:" line as a number from 0 to 100, or null
export function parseConfidence(reply: string): number | null {
  const match = reply.match(/CONFIDENCE:\s*\**\s*(\d{1,3})/i);          // first number after the label
  return match ? Math.min(100, Number(match[1])) : null;                // cap at 100 in case the model gets creative
}

// findSofa looks a name up in the catalog, ignoring case
export function findSofa(name: string | null) {
  return CATALOG.find((s) => s.name.toLowerCase() === (name ?? '').toLowerCase()); // undefined means invented or missing
}
