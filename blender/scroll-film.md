# A film you scroll

One continuous shot, rendered as pictures, moved by the scroll bar. It looks like live 3D but carries Cycles light and detail, even on a phone.

## When to choose it

- **Rendered film:** the camera path is fixed and the light or material matters more than freedom.
- **Live 3D (three.js):** the visitor must turn the thing.
- **Generated video:** when no object has to stay identical between shots. It costs money and drifts.

## Order of work

1. **Diagnose first.** List what is wrong with the current version and the cause of each. Every shot must answer one of them.
2. **Storyboard in a table:** shot, what you see, where the scroll is, where the words sit.
3. **One still per shot** at final quality, side by side. Fix light and materials here, where a change costs one frame.
4. **Test the hardest motion alone,** 30 or so frames in a row, before rendering everything.
5. **Render in chunks,** and make the script skip frames that already exist. A crash then costs one frame.

## Numbers that worked

| Thing | Value |
|---|---|
| Rate | 16 frames a second, with neighbouring frames blended while scrolling |
| Length | 17 s, 277 frames, about 10 screens of scroll |
| Size | 1600 px wide for laptop, 608 px for phone, WebP |
| Weight | About 17 MB laptop, under 8 MB phone |
| Render | About 20 s a frame at 22 samples with the denoiser |

- **Phones need their own film.** A cropped 16:9 loses the subject. Change the camera, not the crop.
- **Scroll to time is a smooth curve with slow parts** where there are words. A straight line feels like dragging a slider.
- **Load coarse first:** every 24th frame, then 12th, 6th, 3rd, all. A fast scroller always finds a picture.
- **Keep about 20 frames unpacked.** Throw away what is behind the playhead before what is ahead.
- The first frame is a normal image in the page, so something is there at once.

## Hiding a cut

Push in until the texture fills the screen, cut on the same texture in the next scene, pull out. Overlap five frames.
A colour wipe is a cut wearing a coat. People see it.
