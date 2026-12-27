// Reading words and titles. Both files of the search use it: search.js, and questions.js that comes with the text of the posts.
const MARK = /\p{M}/gu;
export const norm = s => s.normalize('NFKD').replace(MARK, '').replace(/\b(\p{L})\.\s?(?=\p{L}\.)/gu, '$1').toLowerCase().replace(/13[\s-]?f(s?)\b/g, '13f$1').replace(/['’‘]/g, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();

// Podcast titles open with a number and a label: "#169 Book Summary: Turning the Flywheel by Jim Collins". The subject is what follows.
const LABEL = /^(?:(?:book|essay|shareholder letter) (?:summary|breakdown)|top 5 highlights|friday 5):\s*/i;
export const episode = t => t.match(/^#(\d+)/)?.[1] || '';
export const subject = t => t.replace(/^#\d+:?\s*/, '').replace(LABEL, '');
// Long titles read as a name and the rest: "Who is Tom Murphy?" and "Lessons on risk…".
export function split(t) {
  t = subject(t);
  const q = t.match(/^["“](.+?)["”]\s+(by .+?)( \(Part \d.*\))?$/); // "Insanely Simple: The Obsession…" by Ken Segall (Part 2 of 2)
  if (q) { const [a, b] = split(q[1]); return [a + (q[3] || ''), (b ? b + ' ' : '') + q[2]]; }
  const m = t.match(/^(.{3,70}?[?])\s+(.+)$/) || t.match(/^(.{3,80}?):\s+(.+)$/) || t.match(/^(.{3,80}?)\s+[|–—-]\s+(.+)$/);
  return m ? [m[1], m[2]] : [t, ''];
}

// Words that say nothing about the subject.
export const EMPTY = new Set(('all always never often sometimes maybe soon later again already personal cant wont didnt doesnt arent wasnt guy seem seems actually ever even still everything everyone anything anyone nothing everybody matter matters bad deal dealing handle handling a an and any are as at be been being but by can could did do does doing dont for from get getting give go going got had has have having he her him his how i if im in into is isnt it its ive just know let lets like made make makes many me more most much my need needs no not of on one or our out over really s should so some somebody someone something t tell than that the their them then there these they thing things this those to too up us use using very was way ways we were what whats when where which while who whom why will with would you your about best good better people person ' +
  'advice tips help helps helped helping needed needing wants wanted wanting uses gets gotten makes gives given goes went lets been its find show example examples').split(' '));

// Two words that are one idea.
const PHRASE = [[/\bburn(?:ed|t|ing)?[ -]?out\b/g, 'burnout'], [/\b(?:let|letting) (?:\w+ )?go\b/g, 'dismiss'], [/\blaid off\b/g, 'fired'], [/\bfir(?:e|ing) (?:someone|somebody|people|staff|an? |my |the |employee|bad)/g, 'dismiss '], [/\bturned down\b/g, 'rejected'], [/\bco[ -]founder/g, 'cofounder'], [/\bgive up\b|\bgiving up\b/g, 'quit'], [/\bget over\b/g, 'recover']];
const one = (q) => PHRASE.reduce((t, [a, b]) => t.replace(a, b), norm(q));
export const matter = (q) => { const l = one(q).split(' ').filter((w) => w && !EMPTY.has(w)); return [...new Set(l)]; };
// Questions the site has nothing on, though its posts share a word or two with them. Each names the one subject that is nearest: a topic's address, or a post's.
const NOTHING = [[/\b(?:write|writing|make|making|draft|drafting|need|update|updating) (?:a|my|your|our) (?:last )?will\b(?! (?:to|power|stronger)\b)/, 'money-and-investing'],
  [/\b(?:free|spare|empty) weekend\b|\bweekend (?:away|trip|getaway)\b/, '106'],
  [/\bpromot(?:ion|ed)\b.*\b(?:feel|felt|feeling) (?:\w+ )?(?:nothing|empty|numb|hollow|flat)\b|\b(?:feel|felt|feeling) (?:nothing|empty|numb|hollow|flat)\b.*\bpromot(?:ion|ed)\b/, 'life-lessons']];
export const nothing = (q) => { const t = norm(q); return NOTHING.find(([re]) => re.test(t))?.[1]; };
