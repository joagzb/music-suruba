# ruff: noqa: N999

PITCH_CLASS_MIN = 0  # Lowest pitch class (C).
PITCH_CLASS_MAX = 11  # Highest pitch class (B).

MIDI_MIN = 0  # Lowest MIDI note, velocity, or program value.
MIDI_MAX = 127  # Highest MIDI note, velocity, or program value.

MODE_MIN = 0  # Minor-mode encoding.
MODE_MAX = 1  # Major-mode encoding.

BPM_MIN = 65  # Lower tempo bound in beats per minute.
BPM_MAX = 165  # Upper tempo bound in beats per minute.

FORM_PATTERNS = ("AABA", "ABAB", "AA'BA")  # Allowed macrostructure patterns.

REGISTER_BANDS = ("B", "M", "A")  # Low, middle, and high register codes.

HARMONIC_DEGREES = ("I", "II", "III", "IV", "V", "VI", "VII")  # Scale-degree labels.

CHORD_QUALITIES = ("M", "m", "dim")  # Major, minor, and diminished chord labels.
CHORD_EXTENSIONS = ("none", "7")  # Supported chord extensions.

CADENCE_TYPES = ("authentic_V_I_or_V_i", "deceptive_V_vi")  # Supported cadence labels.
GRID_SIZES = (12, 16)  # Allowed Euclidean rhythm grid lengths.
MIN_PULSES = 2  # Minimum number of onsets in a Euclidean rhythm.
MIN_ROTATION = 0  # Lowest circular rhythm rotation.
CONTOUR_DIRECTIONS = (-2, -1, 0, 1, 2)  # Quantized melodic contour directions.
CHORD_TONE_BIAS_MIN = 0.5  # Lower bound for chord-tone preference.
CHORD_TONE_BIAS_MAX = 0.9  # Upper bound for chord-tone preference.
INTERVAL_VARIANCE_MIN = 0.0  # Lowest melodic interval variance target.
PITCH_STEP_SEMITONES = 1  # One semitone of pitch movement.

RATING_MIN = 1  # Lowest accepted listener rating.
RATING_MAX = 10  # Highest accepted listener rating.
REFERENCE_RATING_MIN = 7  # Minimum rating that always selects a reference song.

FITNESS_MIN = 0.0  # Minimum normalized fitness component or weight.
FITNESS_MAX = 1.0  # Maximum normalized fitness component or weight.

HYBRID_WEIGHTS = (
    0.7,
    0.1,
    0.2,
)  # Preference, rules, and imitation weights, respectively.

INTERACTIVE_GENERATIONS_MIN = 3  # Minimum planned generations between listener queries.
INTERACTIVE_GENERATIONS_MAX = 5  # Maximum planned generations between listener queries.
INTERACTIVE_QUERY_CANDIDATES_MIN = 5  # Minimum planned candidates per listener query.
INTERACTIVE_QUERY_CANDIDATES_MAX = 6  # Maximum planned candidates per listener query.

SURROGATE_DESCRIPTORS_PER_VOICE = 24  # Planned surrogate descriptor count per voice.
