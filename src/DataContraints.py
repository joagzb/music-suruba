# ruff: noqa: N999
"""Shared, explicitly specified ranges for the symbolic music project.

The filename follows the project owner's requested spelling. Interval variance
is reference-derived; no fixed upper bound or quantization step is specified.
"""

PITCH_CLASS_MIN = 0
PITCH_CLASS_MAX = 11

MIDI_MIN = 0
MIDI_MAX = 127

MODE_MIN = 0
MODE_MAX = 1

BPM_MIN = 65
BPM_MAX = 165

FORM_PATTERNS = ("AABA", "ABAB", "AA'BA")

REGISTER_BANDS = ("B", "M", "A")

HARMONIC_DEGREES = ("I", "II", "III", "IV", "V", "VI", "VII")

CHORD_QUALITIES = ("M", "m", "dim")
CHORD_EXTENSIONS = ("none", "7")

CADENCE_TYPES = ("authentic_V_I_or_V_i", "deceptive_V_vi")
GRID_SIZES = (8, 12, 16)
MIN_PULSES = 2
MIN_ROTATION = 0
CONTOUR_DIRECTIONS = (-2, -1, 0, 1, 2)
CHORD_TONE_BIAS_MIN = 0.5
CHORD_TONE_BIAS_MAX = 0.9
INTERVAL_VARIANCE_MIN = 0.0
PITCH_STEP_SEMITONES = 1

RATING_MIN = 1
RATING_MAX = 10
REFERENCE_RATING_MIN = 7

FITNESS_MIN = 0.0
FITNESS_MAX = 1.0

HYBRID_WEIGHTS = (0.4, 0.3, 0.3)

INTERACTIVE_GENERATIONS_MIN = 3
INTERACTIVE_GENERATIONS_MAX = 5
INTERACTIVE_QUERY_CANDIDATES_MIN = 5
INTERACTIVE_QUERY_CANDIDATES_MAX = 6

SURROGATE_DESCRIPTORS_PER_VOICE = 24
