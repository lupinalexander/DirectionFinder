-- =============================================
-- Supported interface languages
-- idLanguage: GOST 7.75-97 numeric code
-- languageCode: ISO 639-1 two-letter code
-- =============================================

CREATE TABLE refLanguages
(
    idLanguage   INTEGER PRIMARY KEY,
    languageCode TEXT NOT NULL UNIQUE,
    languageName TEXT NOT NULL,
    comment      TEXT
);

-- =============================================
-- Signal display modes
-- =============================================

CREATE TABLE refSignalModes
(
    idSignalMode   INTEGER PRIMARY KEY,
    signalModeCode TEXT NOT NULL UNIQUE,
    comment        TEXT
);

-- =============================================
-- Empty cell marking modes
-- =============================================

CREATE TABLE refMarkingModes
(
    idMarkingMode   INTEGER PRIMARY KEY,
    markingModeCode TEXT NOT NULL UNIQUE,
    comment         TEXT
);

-- =============================================
-- Player profiles
-- =============================================

CREATE TABLE dataPlayers
(
    idPlayer   INTEGER PRIMARY KEY,
    playerName TEXT NOT NULL UNIQUE,
    createdAt  TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    comment    TEXT,

    CHECK (length(trim(playerName)) > 0)
);

-- =============================================
-- Player settings
-- =============================================

CREATE TABLE dataPlayerSettings
(
    idPlayer           INTEGER PRIMARY KEY,
    idLanguage         INTEGER NOT NULL DEFAULT 570,

    -- Game board settings
    boardWidth         INTEGER NOT NULL DEFAULT 10,
    boardHeight        INTEGER NOT NULL DEFAULT 10,
    foxCount           INTEGER NOT NULL DEFAULT 8,
    allowMultipleFoxes INTEGER NOT NULL DEFAULT 1,

    -- Player assistance settings
    idSignalMode       INTEGER NOT NULL DEFAULT 2,
    idMarkingMode      INTEGER NOT NULL DEFAULT 2,
    highlightLines     INTEGER NOT NULL DEFAULT 1,

    -- Interface settings
    showCoordinates    INTEGER NOT NULL DEFAULT 1,
    showControls       INTEGER NOT NULL DEFAULT 1,
    showMoveCount      INTEGER NOT NULL DEFAULT 1,
    showTimer          INTEGER NOT NULL DEFAULT 1,
    confirmNewGame     INTEGER NOT NULL DEFAULT 1,

    comment            TEXT,

    -- Foreign keys
    FOREIGN KEY (idPlayer)
        REFERENCES dataPlayers (idPlayer),

    FOREIGN KEY (idLanguage)
        REFERENCES refLanguages (idLanguage),

    FOREIGN KEY (idSignalMode)
        REFERENCES refSignalModes (idSignalMode),

    FOREIGN KEY (idMarkingMode)
        REFERENCES refMarkingModes (idMarkingMode),

    -- Game board constraints
    CHECK (boardWidth > 0),
    CHECK (boardHeight > 0),
    CHECK (foxCount > 0),

    -- Boolean constraints
    CHECK (allowMultipleFoxes IN (0, 1)),
    CHECK (highlightLines IN (0, 1)),
    CHECK (showCoordinates IN (0, 1)),
    CHECK (showControls IN (0, 1)),
    CHECK (showMoveCount IN (0, 1)),
    CHECK (showTimer IN (0, 1)),
    CHECK (confirmNewGame IN (0, 1)),

    -- Fox count must not exceed the number of cells
    -- when multiple foxes per cell are prohibited
    CHECK (
        allowMultipleFoxes = 1
        OR foxCount <= boardWidth * boardHeight
    )
);

-- =============================================
-- Application settings
-- =============================================

CREATE TABLE dataAppSettings
(
    idAppSettings   INTEGER PRIMARY KEY DEFAULT 1,
    idCurrentPlayer INTEGER NOT NULL,

    -- Window size and position
    windowWidth     INTEGER,
    windowHeight    INTEGER,
    windowLeft      INTEGER,
    windowTop       INTEGER,
    windowMaximized INTEGER NOT NULL DEFAULT 0,

    comment         TEXT,

    -- Foreign keys
    FOREIGN KEY (idCurrentPlayer)
        REFERENCES dataPlayers (idPlayer),

    -- Single-row table constraint
    CHECK (idAppSettings = 1),

    -- Window size constraints
    CHECK (windowWidth > 0),
    CHECK (windowHeight > 0),

    -- Boolean constraints
    CHECK (windowMaximized IN (0, 1))
);