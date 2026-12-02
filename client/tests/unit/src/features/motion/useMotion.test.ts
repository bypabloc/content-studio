import { describe, expect, it } from 'vitest';

import { type Composition, stillFrames } from '@/features/motion/useMotion';

const base: Composition = { id: 'a', theme: 'violet-night', formats: ['9x16'], requires: [], fps: 30, duration_s: 30, props: {} };

describe('stillFrames (spec 051, 02-diseño §4.2)', () => {
  it('WHEN the composition lasts 30 s at 30 fps THEN the first, middle and 45 before the end', () => {
    expect(stillFrames(base)).toEqual([0, 450, 855]);
  });

  it('WHEN it is shorter than 45 frames THEN the frames do not repeat or go negative', () => {
    expect(stillFrames({ ...base, duration_s: 1 })).toEqual([0, 15]);
  });
});
