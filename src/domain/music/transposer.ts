import { Interval, Note } from 'tonal';

const SHARPS = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];
const FLATS = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B'];
const MIXED = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B'];
const SPECIAL: Record<string, number> = { Cb:11, 'B#':0, Fb:4, 'E#':5 };
const TOKEN = /(?<![A-Za-z0-9#])([A-G](?:#|b)?)([0-9A-Za-z+\-º°ø()\/,#]*)/g;
const CHORD_WORDS = /(?:maj|min|sus|add|dim|aug|m|M|º|°|ø|alt|\d|#|b|\/)/;

function pitchClass(root: string): number | null {
  if (root in SPECIAL) return SPECIAL[root] ?? null;
  const midi = Note.midi(`${root}4`);
  return typeof midi === 'number' ? ((midi % 12) + 12) % 12 : null;
}
function transposeChord(token: string, semitones: number): string {
  if (semitones % 12 === 0) return token;
  const match = /^([A-G](?:#|b)?)(.*)$/.exec(token);
  if (!match) return token;
  const root = match[1] ?? token;
  const transposeRoot = (root: string): string => {
    const pc = pitchClass(root);
    if (pc === null) return root;
    const target = (pc + semitones % 12 + 12) % 12;
    const table = root.includes('b') ? FLATS : root.includes('#') ? SHARPS : MIXED;
    // Tonal validates the chromatic pitch operation; explicit legacy spelling keeps enharmonics stable.
    const note = Note.transpose(`${root}4`, Interval.fromSemitones(semitones));
    return note ? (table[target] ?? root) : root;
  };
  let suffix = match[2] ?? '';
  suffix = suffix.replace(/\/([A-G](?:#|b)?)(?=$|[0-9b#+\-])/g, (_all, bass: string) => `/${transposeRoot(bass)}`);
  return transposeRoot(root) + suffix;
}
function isChordToken(token: string): boolean {
  const m = /^([A-G](?:#|b)?)(.*)$/.exec(token);
  if (!m || !m[1] || (!Note.midi(`${m[1]}4`) && !(m[1] in SPECIAL))) return false;
  const suffix = m[2] ?? '';
  if (!suffix) return true;
  return /^[0-9A-Za-z+\-º°ø()\/,#]*$/.test(suffix) && (CHORD_WORDS.test(suffix) || /\/[A-G]/.test(suffix));
}
function chordLine(line: string): boolean {
  if (/^\s*\[cf\][\s\S]*\[\/cf\]\s*$/.test(line)) return true;
  const clean = line.replace(/^\s*(?:(?:[A-Za-zÀ-ÿ]|\d+|[xX])\s*)?\|\s?/, '').replace(/<linha>/g, ' ')
    .replace(/^\s*\d+\s*(?:a|ª|º)?\s+PARTE\s*:\s*/i, '');
  const tokens = clean.trim().split(/\s+/).filter(Boolean).filter(token => !/^(?:\||\d+|\d*[xX]|\(|\))$/.test(token) && !/^\([^)]*\)$/.test(token));
  if (!tokens.length) return false;
  const valid = tokens.filter(isChordToken);
  const strong = valid.some(token => CHORD_WORDS.test(token.slice(1)));
  return valid.length === tokens.length || (valid.length / tokens.length >= 0.6 && strong);
}
function transformLine(line: string, amount: number): string {
  if (!amount) return line;
  if (chordLine(line)) return line.replace(TOKEN, (token) => transposeChord(token, amount));
  if (/\bTom\s*:/i.test(line)) return line.replace(/(Tom\s*:\s*)([A-G](?:#|b)?)/i, (_m, p, key) => p + transposeChord(key, amount));
  // Inline chord notation is explicit in the legacy material: [Em], [C/G].
  return line.replace(/\[([A-G](?:#|b)?[0-9A-Za-z+\-º°ø()\/,#]*)\]/g, (whole, token: string) => isChordToken(token) ? `[${transposeChord(token, amount)}]` : whole);
}
export function transposeContent(content: string, semitones: number): string {
  if (!Number.isInteger(semitones)) return content;
  return content.split('\n').map((line) => transformLine(line, semitones)).join('\n');
}
export function keyAfterTranspose(key: string | null | undefined, semitones: number): string | null {
  if (!key) return null;
  return transposeChord(key, semitones);
}
export function semitonesToKey(originalKey: string, targetKey: string): number | null {
  const originalRoot = /^([A-G](?:#|b)?)/.exec(originalKey)?.[1];
  const targetRoot = /^([A-G](?:#|b)?)/.exec(targetKey)?.[1];
  if (!originalRoot || !targetRoot) return null;
  const originalPitch = pitchClass(originalRoot);
  const targetPitch = pitchClass(targetRoot);
  if (originalPitch === null || targetPitch === null) return null;
  return (targetPitch - originalPitch + 12) % 12;
}
