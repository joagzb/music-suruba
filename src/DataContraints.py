# ruff: noqa: N999
from enum import StrEnum
from pathlib import Path


class TimeSignature(StrEnum):
    TRIPLE = "3/4"
    COMMON = "4/4"


class Subdivision(StrEnum):
    BINARY = "binary"
    TERNARY = "ternary"


class RegisterBand(StrEnum):
    LOW = "low"
    MID = "mid"
    HIGH = "high"


REGISTER_BAND_VALUES = (RegisterBand.LOW.value, RegisterBand.MID.value, RegisterBand.HIGH.value)
GENOTYPE_BLOCKS = ("macro", "harmony", "rhythm", "contour_timbre")
MACRO_FIELDS = ("pitch_class", "mode", "bpm_q", "time_signature", "form_pattern", "register_band", "dyn_arc")
HARMONY_FIELDS = ("harmonic_complexity",)
EUCLIDEAN_PATTERN_FIELDS = ("k", "n", "rot")
EUCLIDEAN_PATTERN_NAMES = ("mel_euclidean", "bass_euclidean")
RHYTHM_FIELDS = (*EUCLIDEAN_PATTERN_NAMES, "syncopation_target", "subdivision")
CONTOUR_TIMBRE_FIELDS = ("note_density", "chord_tone_bias", "timbre_profile")
TIMBRE_PROFILE_FIELDS = ("brightness", "attack", "roughness")

PITCH_CLASS_COUNT = 12
PITCH_CLASS_MIN = 0
PITCH_CLASS_MAX = PITCH_CLASS_COUNT - 1
MODE_MIN = 0
MODE_MAX = 1
BPM_MIN = 65
BPM_MAX = 165
MACRO_INTEGER_RANGES = (
    ("pitch_class", PITCH_CLASS_MIN, PITCH_CLASS_MAX),
    ("mode", MODE_MIN, MODE_MAX),
    ("bpm_q", BPM_MIN, BPM_MAX),
)
FORM_LENGTH = 4
FORM_SECTION_LABELS = "ABCD"
DYNAMIC_ARC_LENGTH = 4
DYNAMIC_MIN = 0.2
DYNAMIC_MAX = 1
CHORD_TONE_BIAS_MIN = 0.5
CHORD_TONE_BIAS_MAX = 0.9

COMPACT_GRID_SIZE = 12  # Triple meter or common time with ternary subdivision.
FULL_GRID_SIZE = 16  # Common time with binary subdivision.
GRID_SIZES = (COMPACT_GRID_SIZE, FULL_GRID_SIZE)
MIN_PULSES = 2
MIN_ROTATION = 0
DESCRIPTOR_DECIMAL_PLACES = 4

MUTATION_FORM_PATTERNS = ("AAAA", "AAAB", "AABA", "AABB", "ABAA", "ABAB", "ABBA", "ABCA", "ABCD")
PITCH_MUTATION_OFFSETS = (-2, -1, 1, 2)
TEMPO_MUTATION_MIN_STEP = 2
TEMPO_MUTATION_MAX_STEP = 5
CONTINUOUS_MUTATION_STEP = 0.05
MACRO_MUTATION_FIELDS = ("pitch", "mode", "tempo", "meter", "form", "register", "dynamics")
RHYTHM_MUTATION_FIELDS = ("mel_k", "mel_rot", "bass_k", "bass_rot", "syncopation", "subdivision")
# Keep the order stable for seeded runs and custom random sources.
MUTATION_FIELDS = (
    *MACRO_MUTATION_FIELDS,
    "harmony",
    *RHYTHM_MUTATION_FIELDS,
    "density",
    "bias",
    *TIMBRE_PROFILE_FIELDS,
)


# Ratings and fitness

RATING_MIN = 1
RATING_MAX = 10
REFERENCE_RATING_MIN = 7
REFERENCE_QUARTILE_DIVISOR = 4

FITNESS_MIN = 0.0
FITNESS_MAX = 1.0
HYBRID_WEIGHTS = (0.7, 0.1, 0.2)  # Preference, rules, and imitation, respectively.
WEIGHT_SUM_TOLERANCE = 1e-12

NEIGHBOR_COUNT_CANDIDATES = (3, 5, 7)
EXACT_MATCH_DISTANCE_THRESHOLD = 1e-12
INVERSE_DISTANCE_SMOOTHING = 1e-6


# Dataset and record metadata

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DATA_FOLDER = REPOSITORY_ROOT / "data"

MIN_RATED_SONGS = 2
SEED_GENERATION = 0
MAX_GENERATION = 10**9
SOURCE_METADATA_FIELDS = ("title", "artist")
SEED_LOUDNESS_MIN_LUFS = -14.1
SEED_LOUDNESS_MAX_LUFS = -13.9
# Preserve the original integer bounds in validation messages.
CHILD_LOUDNESS_TARGET_LUFS = -14
CHILD_ID_TEMPLATE = "gen{generation}_child_{index:03d}"
EVALUATION_FIELDS = ("fitness", "predicted_rating", "fitness_components")


# Evolution defaults

DEFAULT_GENERATIONS = 1
DEFAULT_CROSSOVER_PROBABILITY = 0.8
DEFAULT_MUTATION_PROBABILITY = 0.05
DEFAULT_ELITE_COUNT = 0
DEFAULT_MAX_ELITE_GENERATIONS = 3

MUSIC_DEFAULT_GENERATIONS = 10
MUSIC_DEFAULT_ELITE_COUNT = 2


# Original symbolic music and interactive constraints

MIDI_MIN = 0
MIDI_MAX = 127
FORM_PATTERNS = ("AABA", "ABAB", "AA'BA")
REGISTER_BANDS = ("B", "M", "A")
HARMONIC_DEGREES = ("I", "II", "III", "IV", "V", "VI", "VII")
CHORD_QUALITIES = ("M", "m", "dim")
CHORD_EXTENSIONS = ("none", "7")
CADENCE_TYPES = ("authentic_V_I_or_V_i", "deceptive_V_vi")
CONTOUR_DIRECTIONS = (-2, -1, 0, 1, 2)
INTERVAL_VARIANCE_MIN = 0.0
PITCH_STEP_SEMITONES = 1
INTERACTIVE_GENERATIONS_MIN = 3
INTERACTIVE_GENERATIONS_MAX = 5
INTERACTIVE_QUERY_CANDIDATES_MIN = 5
INTERACTIVE_QUERY_CANDIDATES_MAX = 6
SURROGATE_DESCRIPTORS_PER_VOICE = 24
