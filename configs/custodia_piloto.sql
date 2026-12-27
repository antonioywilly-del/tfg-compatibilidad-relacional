-- DEC-060. Esquema vacío para ensayos ficticios en SQLite 3.37 o posterior.
-- Activar las claves externas en cada conexión, antes de abrir una transacción.
PRAGMA foreign_keys = ON;
BEGIN;

CREATE TABLE personas (
    person_id         TEXT PRIMARY KEY CHECK (length(person_id) = 32),
    huella_personal   TEXT NOT NULL UNIQUE CHECK (length(huella_personal) = 64),
    alta_utc          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;

-- El orden de los identificadores es técnico. No representa H/M ni el orden de envío.
CREATE TABLE relaciones (
    relationship_id   TEXT PRIMARY KEY CHECK (length(relationship_id) = 32),
    person_a_id       TEXT NOT NULL REFERENCES personas,
    person_b_id       TEXT NOT NULL REFERENCES personas,
    alta_utc          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (person_a_id < person_b_id),
    UNIQUE (person_a_id, person_b_id)
) STRICT;

CREATE TABLE invitaciones (
    invitation_id     TEXT PRIMARY KEY CHECK (length(invitation_id) = 32),
    relationship_id   TEXT NOT NULL REFERENCES relaciones,
    person_id         TEXT NOT NULL REFERENCES personas,
    huella_invitacion TEXT NOT NULL UNIQUE CHECK (length(huella_invitacion) = 64),
    emitida_utc       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    revocada_utc      TEXT CHECK (revocada_utc >= emitida_utc)
) STRICT;

-- Se conserva la huella de las invitaciones retiradas. No se vuelven a asignar.
CREATE UNIQUE INDEX una_invitacion_vigente ON invitaciones(relationship_id, person_id)
    WHERE revocada_utc IS NULL;

-- Solo entran envíos cuya aceptación ya se verificó en la fuente.
-- Se conservan los reenvíos para revisión, sin escoger el primero o el último.
CREATE TABLE envios (
    response_id             TEXT PRIMARY KEY CHECK (length(trim(response_id)) > 0),
    invitation_id           TEXT NOT NULL REFERENCES invitaciones,
    fecha_respuesta         TEXT NOT NULL CHECK (datetime(fecha_respuesta) IS NOT NULL),
    version_formulario      TEXT NOT NULL CHECK (length(trim(version_formulario)) > 0),
    version_consentimiento  TEXT NOT NULL CHECK (length(trim(version_consentimiento)) > 0)
) STRICT;

-- Una retirada verificada puede afectar a una relación o a todas las de una persona.
CREATE TABLE retiradas (
    retirada_id       TEXT PRIMARY KEY CHECK (length(retirada_id) = 32),
    person_id         TEXT NOT NULL REFERENCES personas,
    relationship_id   TEXT REFERENCES relaciones,
    registrada_utc    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    propagada_utc     TEXT CHECK (propagada_utc >= registrada_utc)
) STRICT;

CREATE VIEW miembros AS
    SELECT relationship_id, person_a_id AS person_id FROM relaciones
    UNION ALL
    SELECT relationship_id, person_b_id FROM relaciones;

CREATE VIEW bloqueos AS
    SELECT DISTINCT m.relationship_id
    FROM miembros m JOIN retiradas r ON r.person_id = m.person_id
    WHERE r.relationship_id IS NULL OR r.relationship_id = m.relationship_id;

CREATE TRIGGER verificar_alta BEFORE INSERT ON relaciones
WHEN EXISTS (SELECT 1 FROM retiradas WHERE relationship_id IS NULL
             AND person_id IN (NEW.person_a_id, NEW.person_b_id))
BEGIN
    SELECT RAISE(ABORT, 'Retirada global registrada');
END;

CREATE TRIGGER verificar_retirada BEFORE INSERT ON retiradas
WHEN NEW.relationship_id IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM miembros WHERE relationship_id = NEW.relationship_id AND person_id = NEW.person_id)
BEGIN
    SELECT RAISE(ABORT, 'Retirada ajena a la relación');
END;

CREATE TRIGGER verificar_invitacion BEFORE INSERT ON invitaciones
WHEN NOT EXISTS (SELECT 1 FROM miembros WHERE relationship_id = NEW.relationship_id
                AND person_id = NEW.person_id)
     OR EXISTS (SELECT 1 FROM bloqueos WHERE relationship_id = NEW.relationship_id)
BEGIN
    SELECT RAISE(ABORT, 'Vínculo inexistente o bloqueado');
END;

CREATE TRIGGER verificar_envio BEFORE INSERT ON envios
WHEN NOT EXISTS (
    SELECT 1 FROM invitaciones i WHERE i.invitation_id = NEW.invitation_id
    AND i.revocada_utc IS NULL AND i.relationship_id NOT IN (SELECT relationship_id FROM bloqueos))
BEGIN
    SELECT RAISE(ABORT, 'Invitación desconocida, revocada o bloqueada');
END;

-- Las operaciones del prototipo solo añaden filas o registran los dos cierres.
CREATE TRIGGER fijar_persona BEFORE UPDATE ON personas
BEGIN SELECT RAISE(ABORT, 'Identidad estable'); END;
CREATE TRIGGER fijar_par BEFORE UPDATE ON relaciones
BEGIN SELECT RAISE(ABORT, 'Par estable'); END;
CREATE TRIGGER fijar_envio BEFORE UPDATE ON envios
BEGIN SELECT RAISE(ABORT, 'Conservar el envío original'); END;
CREATE TRIGGER fijar_invitacion BEFORE UPDATE ON invitaciones
WHEN OLD.revocada_utc IS NOT NULL OR NEW.revocada_utc IS NULL
    OR NEW.invitation_id != OLD.invitation_id OR NEW.person_id != OLD.person_id
    OR NEW.relationship_id != OLD.relationship_id OR NEW.huella_invitacion != OLD.huella_invitacion
    OR NEW.emitida_utc != OLD.emitida_utc
BEGIN SELECT RAISE(ABORT, 'Solo se permite revocar una invitación'); END;
CREATE TRIGGER fijar_retirada BEFORE UPDATE ON retiradas
WHEN OLD.propagada_utc IS NOT NULL OR NEW.propagada_utc IS NULL
    OR NEW.retirada_id != OLD.retirada_id OR NEW.person_id != OLD.person_id
    OR NEW.relationship_id IS NOT OLD.relationship_id OR NEW.registrada_utc != OLD.registrada_utc
BEGIN SELECT RAISE(ABORT, 'Solo se permite documentar la propagación'); END;

-- El resultado describe únicamente la recepción. La revisión de S04 es posterior.
CREATE VIEW control_par AS
WITH recuentos AS (
    SELECT m.relationship_id, m.person_id, count(e.response_id) AS n,
           count(CASE WHEN i.revocada_utc IS NOT NULL THEN e.response_id END) AS revocados
    FROM miembros m LEFT JOIN invitaciones i USING (relationship_id, person_id)
    LEFT JOIN envios e USING (invitation_id)
    GROUP BY m.relationship_id, m.person_id
)
SELECT relationship_id, sum(n) AS total_envios,
    CASE WHEN relationship_id IN (SELECT relationship_id FROM bloqueos) THEN 'retirada'
         WHEN max(n) > 1 OR sum(revocados) > 0 THEN 'revisar'
         WHEN min(n) = 1 THEN 'dos_envios'
         WHEN sum(n) = 1 THEN 'falta_un_envio'
         ELSE 'sin_envios' END AS estado
FROM recuentos GROUP BY relationship_id;

CREATE VIEW enlace_revision AS
SELECT e.response_id, i.person_id, i.relationship_id
FROM envios e JOIN invitaciones i USING (invitation_id)
JOIN control_par c USING (relationship_id)
WHERE c.estado = 'dos_envios';
COMMIT;
