# Plugin FX Chain Recipes

Plugin names are examples, not requirements. Gain-match bypass comparisons and preserve an unprocessed source.

## Dialogue cleanup

**Typical order:** clip gain → corrective RX processing → EQ → dynamics → de-essing → loudness check

1. Repair only audible problems; do not process every module by default.
2. Use spectral repair or de-click before broadband noise reduction.
3. Apply conservative denoising while monitoring musical noise and consonant damage.
4. Correct resonances with narrow EQ only when they remain consistent.
5. Use light compression for control, then de-ess in context.
6. Check intelligibility, room-tone continuity, peaks and delivery loudness.

**Tools:** iZotope RX, FabFilter Pro-Q/Pro-C/Pro-DS, Waves equivalents and DAW-native processors.

## AI voice refinement

**Typical order:** edit/comp → artifact repair → tonal match → dynamics → de-essing → level and QC

- Compare generated output with the source for timbre, pacing and performance intent.
- Repair isolated clicks, gaps or resonances before broad processing.
- Avoid aggressive formant correction that makes identity less stable.
- Use tonal matching as guidance, then confirm by ear.
- Check breaths, word endings, plosives and phrase transitions separately.
- Export a processed result and a minimally processed alternative when judgment is uncertain.

## Drum impact chain

**Typical order:** transient shaping → saturation → tone EQ → clipping → optional bus compression

- Use DS-10 Drum Shaper or a comparable envelope tool to balance attack and sustain.
- Add harmonics with saturation before increasing level.
- Use D16 Devastor2, Decimort2 or RX950 deliberately for texture, not automatically on the full spectrum.
- Clip peaks in small stages and level-match the bypass comparison.

## Bass presence chain

**Typical order:** corrective EQ → saturation/distortion parallel → dynamics → mono/phase check

- Protect the fundamental from excessive modulation.
- Create translation through controlled harmonics rather than only level.
- Filter the parallel distortion return and automate it by section.
- Check kick interaction and mono compatibility after every nonlinear stage.

## Atmospheric texture chain

**Typical order:** filter/EQ → modulation → delay → reverb → resampling → final cleanup

- Separate movement from depth: modulation creates motion; delay/reverb create space.
- Automate sends to preserve arrangement contrast.
- Resample long passages and edit the most expressive moments.
- Remove low-frequency buildup and uncontrolled resonant tails.

## Master and delivery QC

1. Confirm sample rate, bit depth and channel format.
2. Check sample peak, true peak where required, integrated loudness and loudness range.
3. Listen to transitions, fades, silence and file boundaries.
4. Compare against references at matched loudness.
5. Reopen exported files and perform a final end-to-end listen.

