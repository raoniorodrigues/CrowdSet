import { describe, expect, it } from 'vitest';
import { keyAfterTranspose, semitonesToKey, transposeContent } from './transposer';

describe('legacy-compatible chord transposition', () => {
  it('moves chord roots, qualities, slash basses and keeps the suffix', () => {
    expect(transposeContent('C#m7/G#  D7(4/9)  Bb/F', 2)).toBe('D#m7/A#  E7(4/9)  C/G');
  });
  it('preserves lyric lines and chord alignment', () => {
    const source = '     Gm7       C/E\nA letra continua aqui\n';
    expect(transposeContent(source, 2)).toBe('     Am7       D/F#\nA letra continua aqui\n');
  });
  it('handles explicit bracket chords and transposes from the original at zero', () => {
    const source = '[Em]palavra [C/G]\n';
    expect(transposeContent(source, 2)).toBe('[F#m]palavra [D/A]\n');
    expect(transposeContent(source, 0)).toBe(source);
  });
  it('keeps legacy enharmonic spelling and key metadata', () => {
    expect(transposeContent('Bb Eb Ab\nTom: F#m', 2)).toBe('C F Bb\nTom: G#m');
    expect(keyAfterTranspose('F#m', 2)).toBe('G#m');
    expect(semitonesToKey('F#m', 'G#m')).toBe(2);
    expect(semitonesToKey('Bb', 'C')).toBe(2);
  });
  it('transposes chords beside legacy section labels and inline Tom metadata', () => {
    expect(transposeContent('PULP FICTION  TOM: E\nE (nX)\n2a PARTE:\nAm G F E\n2| Gm', 1)).toBe('PULP FICTION  TOM: F\nF (nX)\n2a PARTE:\nBbm Ab F# F\n2| Abm');
  });
  it('does not alter unrecognized text or source when offset is zero', () => {
    const source = 'Palavra C# sem validação\nE#7\n';
    expect(transposeContent(source, 0)).toBe(source);
    expect(keyAfterTranspose('Cb', 0)).toBe('Cb');
  });
});
