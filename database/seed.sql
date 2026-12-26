-- =============================================
-- Supported interface languages
-- =============================================

INSERT INTO refLanguages
(
    idLanguage,
    languageCode,
    languageName
)
VALUES
    (45,  'en', 'English'),
    (570, 'ru', 'Русский');


-- =============================================
-- Signal display modes
-- =============================================

INSERT INTO refSignalModes
(
    idSignalMode,
    signalModeCode,
    comment
)
VALUES
    (1, 'classic',      'Original signal values'),
    (2, 'dim_resolved', 'Dim resolved signal values'),
    (3, 'dynamic',      'Show remaining visible foxes');

-- =============================================
-- Empty cell marking modes
-- =============================================

INSERT INTO refMarkingModes
(
    idMarkingMode,
    markingModeCode,
    comment
)
VALUES
    (1, 'manual',    'Manual marking only'),
    (2, 'assisted',  'Manual and group marking'),
    (3, 'automatic', 'Automatic marking with manual override');

-- =============================================
-- Default player profile
-- =============================================

INSERT INTO dataPlayers
(
    playerName
)
VALUES
    ('Игрок 1');

-- =============================================
-- Default player settings
-- =============================================

INSERT INTO dataPlayerSettings
(
    idPlayer
)
SELECT
    idPlayer
FROM dataPlayers;

-- =============================================
-- Default application settings
-- =============================================

INSERT INTO dataAppSettings
(
    idAppSettings,
    idCurrentPlayer
)
SELECT
    1,
    idPlayer
FROM dataPlayers
ORDER BY idPlayer
LIMIT 1;