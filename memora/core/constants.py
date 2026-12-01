"""Project-wide constants: app identity, input limits, page keys and algorithm text."""

# --- App identity -----------------------------------------------------------
APP_NAME = "Memora"
APP_TAGLINE = "Page replacement simulator"
APP_VERSION = "1.0.0"

# --- Input limits (the trace table has to fit in the fixed window) ----------
MIN_FRAMES = 1
MAX_FRAMES = 7
MAX_REFERENCES = 30
MIN_PAGE_NUMBER = 0
MAX_PAGE_NUMBER = 99

# --- Algorithm identifiers --------------------------------------------------
FIFO = "FIFO"
LRU = "LRU"
OPTIMAL = "OPTIMAL"
ALGORITHMS = (FIFO, LRU, OPTIMAL)

# --- Results page views -----------------------------------------------------
SUMMARY_VIEW = "Summary"
COMPARE_ALL = "Compare all"

# --- Page keys (used by the app to switch pages) ----------------------------
PAGE_MAIN_MENU = "main_menu"
PAGE_INPUT = "input"
PAGE_ALGORITHM_SELECT = "algorithm_select"
PAGE_RESULTS = "results"
PAGE_HOW_IT_WORKS = "how_it_works"
PAGE_ABOUT = "about"

# --- Text shown on the "How it works" page and on the algorithm cards -------
ALGORITHM_INFO = {
    FIFO: {
        "summary": "Evicts the page that has been in memory the longest.",
        "rule": (
            "When a fault happens and every frame is full, the page that was "
            "loaded first is replaced. A hit does not change a page's age."
        ),
        "tie_break": (
            "While frames are empty, a new page goes into the first empty frame. "
            "Load times are always different, so there are no ties."
        ),
        "note": "Can suffer from Belady's anomaly: more frames can mean more faults.",
    },
    LRU: {
        "summary": "Evicts the page that was used least recently.",
        "rule": (
            "When a fault happens and every frame is full, the page whose last "
            "use is furthest in the past is replaced. Every hit refreshes that "
            "page's last use."
        ),
        "tie_break": (
            "Last-use times are always different, so there are no ties. Empty "
            "frames are filled first, lowest frame number first."
        ),
        "note": "Needs a record of when each page was last used.",
    },
    OPTIMAL: {
        "summary": "Evicts the page that is needed furthest in the future.",
        "rule": (
            "When a fault happens and every frame is full, the page whose next "
            "use is furthest ahead is replaced. A page that is never used again "
            "is the best victim."
        ),
        "tie_break": (
            "If several pages are never used again, the one in the "
            "lowest-numbered frame is replaced."
        ),
        "note": (
            "Needs knowledge of the future, so real systems cannot use it. It is "
            "the benchmark the others are measured against."
        ),
    },
}
