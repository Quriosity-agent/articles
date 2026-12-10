# Qwen-SVG: Change the Subtitle. Why Does the Voice Still Say Lemon?

Doraemon takes a sip of tea and tastes lemon. Suppose a director asks for mint instead. With a finished MP4, the editor might have to paint out burned-in subtitles. With the SVG supplied by the Qwen team, the line is searchable text. Change the characters, though, and the voice still says lemon. That small revision is a good test of what Qwen-SVG actually unifies.

![One second into the official tea scene: Doraemon holds a cup in front of a sunlit window](imgs/qwen-svg/tea-scene.png)

*Frame from the [official rendered MP4, provided alongside its SVG source](https://github.com/QwenLM/Qwen-SVG#one-code-file-for-visuals-text-and-sound). The movie shows the result; the source shows which parts an editor can address.*

## What makes up a cup of tea?

I parsed the example as XML. The **45,849-byte** file uses a 512 × 288 coordinate system. Its outer document contains **93 paths, 43 groups and two text elements**. The curtains, window frame, eyes and cup-holding arm have identifiable groups. The line asking who put lemon slices in the tea is a text node, not a collection of marks that merely look like writing.

Paths describe outlines and gradients describe color transitions. Motion can be attached to a group as a timed translation, rotation or scale change; the artist needn't redraw every frame. Even writing can take two forms. A subtitle preserves the characters for replacement. In the project's calligraphy example, paths preserve the shapes and order of brushstrokes instead. A text search that works for the subtitle won't edit those strokes. [Project notes and examples.](https://github.com/QwenLM/Qwen-SVG)

## Where is the voice?

The tea file stores its sound data as another layer of markup inside metadata named `av-export-audio`. Count just the shapes in the outer document and you'll miss it. Inside, the declared sample rate is **16,000 Hz** and the sample count is **70,400**: exactly **4.4 seconds** of audio. That arithmetic checks the declared duration, not the accuracy of lip sync.

A browser doesn't natively pronounce cosine coefficients. CodeAudio divides sound into overlapping windows. Its `<cosine>` entries describe selected frequency components; gain controls their level, and `<band>` entries can describe low-level noise energy. JavaScript decodes the numbers and adds adjacent windows where they overlap to recover a waveform. **This is audio reconstruction, not text-to-speech reading the subtitle.** Editing the dialogue on screen therefore leaves the recorded wording intact. [Technical report.](https://github.com/QwenLM/Qwen-SVG/blob/main/Qwen-SVG-tech-report.pdf)

## A useful delivery test

Ask for three revisions to the same asset: recolor the curtain, translate the subtitle, then make the voice speak the translation. The first tests whether an object can be addressed without changing the rest of the room. The second tests both character replacement and whether the longer line still fits. The third requires different speech audio; once it's replaced, the editor still needs to check its timing against the caption and the gesture. **One source document gives each change an address. It doesn't make them the same change.** For localized ads or instructional animation, that distinction matters more than the quality of a single rendered preview.

![Illustration accompanying the Qwen team's announcement](imgs/qwen-svg/announcement.jpg)

*Source: [Qwen's release post](https://x.com/Alibaba_Qwen/status/2130971078004724007). This inspection used the supplied source asset and a frame from its render; no new scene was generated with the model. The report illustrates nine tasks. Those examples establish what the representation can carry, not the cost of long-form production, photorealism or continuity across shots.*
