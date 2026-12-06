"""pastiche clone: rebuild a reference motion piece as an editable, scored motion spec.

Our own take on the MotionClone idea (reference -> editable motion project -> side-by-side score), rebuilt for
this studio: Gemini authors the spec (it watches the clip, not just stills), and one spec drives three renderers
(the Python rasterizer that scores fidelity, an HTML preview, and an After Effects build script).
No MotionClone code is used (that repo has no licence); only the idea.
"""
