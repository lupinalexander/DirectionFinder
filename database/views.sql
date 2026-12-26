-- =============================================
-- Player settings with reference data
-- =============================================

CREATE VIEW viewPlayerSettings AS

SELECT
    p.idPlayer,
    p.playerName,
    p.createdAt,

    -- Interface language
    l.idLanguage,
    l.languageCode,
    l.languageName,

    -- Game board settings
    s.boardWidth,
    s.boardHeight,
    s.foxCount,
    s.allowMultipleFoxes,

    -- Player assistance settings
    sm.idSignalMode,
    sm.signalModeCode,
    mm.idMarkingMode,
    mm.markingModeCode,
    s.highlightLines,

    -- Interface settings
    s.showCoordinates,
    s.showControls,
    s.showMoveCount,
    s.showTimer,
    s.confirmNewGame

FROM dataPlayers AS p

INNER JOIN dataPlayerSettings AS s
    ON p.idPlayer = s.idPlayer

INNER JOIN refLanguages AS l
    ON s.idLanguage = l.idLanguage

INNER JOIN refSignalModes AS sm
    ON s.idSignalMode = sm.idSignalMode

INNER JOIN refMarkingModes AS mm
    ON s.idMarkingMode = mm.idMarkingMode;


-- =============================================
-- Current player settings
-- =============================================

CREATE VIEW viewCurrentPlayerSettings AS

SELECT
    s.*
FROM viewPlayerSettings AS s

INNER JOIN dataAppSettings AS a
    ON s.idPlayer = a.idCurrentPlayer;