-- Entrega 1. SQLite >= 3.37, base nueva y externa. Solo ensayo ficticio.
-- Abrir con tfg.custodia. El diario de exclusiones vive fuera del respaldo.
PRAGMA foreign_keys = ON;
PRAGMA recursive_triggers = ON;
BEGIN;
PRAGMA user_version = 1;

CREATE TABLE instancia (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    uuid TEXT NOT NULL, generacion TEXT NOT NULL,
    revision INTEGER NOT NULL CHECK (revision >= 0),
    secuencia INTEGER NOT NULL CHECK (secuencia >= 0),
    sello BLOB NOT NULL CHECK (length(sello) = 32)
) STRICT;

CREATE TABLE personas (
    person_id TEXT PRIMARY KEY CHECK (length(person_id) = 32),
    huella_personal BLOB NOT NULL UNIQUE CHECK (length(huella_personal) = 32),
    alta_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;

CREATE TABLE pares (
    pair_id TEXT PRIMARY KEY CHECK (length(pair_id) = 32),
    person_a_id TEXT NOT NULL REFERENCES personas,
    person_b_id TEXT NOT NULL REFERENCES personas,
    CHECK (person_a_id < person_b_id),
    UNIQUE (person_a_id, person_b_id)
) STRICT;

-- Las dos FK diferidas exigen ambos roles al confirmar la transacción.
CREATE TABLE episodios (
    relationship_id TEXT PRIMARY KEY CHECK (length(relationship_id) = 32),
    pair_id TEXT NOT NULL REFERENCES pares,
    alta_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    h TEXT GENERATED ALWAYS AS ('H') VIRTUAL,
    m TEXT GENERATED ALWAYS AS ('M') VIRTUAL,
    FOREIGN KEY (relationship_id,h) REFERENCES miembros(relationship_id,role_hm)
        DEFERRABLE INITIALLY DEFERRED,
    FOREIGN KEY (relationship_id,m) REFERENCES miembros(relationship_id,role_hm)
        DEFERRABLE INITIALLY DEFERRED
) STRICT;
CREATE INDEX episodios_par ON episodios(pair_id);

CREATE TABLE miembros (
    relationship_id TEXT NOT NULL REFERENCES episodios,
    person_id TEXT NOT NULL REFERENCES personas,
    role_hm TEXT NOT NULL CHECK (role_hm IN ('H','M')),
    PRIMARY KEY (relationship_id,role_hm),
    UNIQUE (relationship_id,person_id)
) STRICT;
CREATE INDEX miembros_persona ON miembros(person_id);

CREATE TABLE invitaciones (
    invitation_id TEXT PRIMARY KEY CHECK (length(invitation_id) = 32),
    relationship_id TEXT NOT NULL,
    person_id TEXT NOT NULL,
    huella_invitacion BLOB NOT NULL UNIQUE CHECK (length(huella_invitacion) = 32),
    emitida_utc INTEGER NOT NULL CHECK (emitida_utc > 0),
    revocada_utc INTEGER CHECK (revocada_utc >= emitida_utc),
    FOREIGN KEY (relationship_id,person_id) REFERENCES miembros(relationship_id,person_id)
) STRICT;
CREATE UNIQUE INDEX una_vigente ON invitaciones(relationship_id,person_id)
    WHERE revocada_utc IS NULL;

-- Instantes en segundos Unix UTC. Se conserva cada decisión, incluso la negativa.
CREATE TABLE consentimientos (
    orden INTEGER PRIMARY KEY,
    evidence_id TEXT NOT NULL UNIQUE CHECK (length(evidence_id) = 32),
    invitation_id TEXT NOT NULL REFERENCES invitaciones,
    ambito TEXT NOT NULL CHECK (ambito = 'ESTUDIO_A'),
    version TEXT NOT NULL CHECK (length(version) BETWEEN 1 AND 48
        AND version NOT GLOB '*[^A-Za-z0-9._-]*'),
    desde INTEGER NOT NULL CHECK (desde > 0),
    hasta INTEGER CHECK (hasta > desde),
    decision INTEGER NOT NULL CHECK (decision IN (0,1)),
    UNIQUE (invitation_id,evidence_id)
) STRICT;
CREATE INDEX evidencia_invitacion ON consentimientos(invitation_id,orden);

-- Solo metadatos de enlace. E2 determinará las revisiones nativas del origen.
CREATE TABLE envios (
    envio_id TEXT PRIMARY KEY CHECK (length(envio_id) = 32),
    invitation_id TEXT NOT NULL REFERENCES invitaciones,
    evidence_id TEXT NOT NULL,
    referencia_opaca BLOB NOT NULL UNIQUE CHECK (length(referencia_opaca) = 32),
    fecha_utc INTEGER NOT NULL,
    version_formulario TEXT NOT NULL CHECK (version_formulario = 'PILOT_CSV_20261229'),
    FOREIGN KEY (invitation_id,evidence_id) REFERENCES consentimientos(invitation_id,evidence_id)
) STRICT;

CREATE TABLE incidencias (
    incident_id TEXT PRIMARY KEY CHECK (length(incident_id) = 32),
    clave_idempotencia BLOB NOT NULL UNIQUE CHECK (length(clave_idempotencia) = 32),
    tipo TEXT NOT NULL CHECK (tipo IN ('REENVIO','DUPLICADO','EDICION','CODIGO_INVALIDO',
        'CONSENTIMIENTO','VINCULACION','TEMPORAL','Q14','REVISION')),
    relationship_id TEXT REFERENCES episodios,
    estado TEXT NOT NULL DEFAULT 'ACTIVA' CHECK (estado IN ('ACTIVA','EN_REVISION','RESUELTA')),
    alta_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;

CREATE TABLE retiradas (
    withdrawal_id TEXT PRIMARY KEY CHECK (length(withdrawal_id) = 32),
    person_id TEXT NOT NULL REFERENCES personas,
    relationship_id TEXT REFERENCES episodios,
    fecha_utc INTEGER NOT NULL CHECK (fecha_utc > 0),
    UNIQUE (person_id,relationship_id),
    FOREIGN KEY (relationship_id,person_id) REFERENCES miembros(relationship_id,person_id)
) STRICT;
CREATE UNIQUE INDEX una_global ON retiradas(person_id) WHERE relationship_id IS NULL;

CREATE TABLE propagaciones (
    withdrawal_id TEXT NOT NULL REFERENCES retiradas,
    destino TEXT NOT NULL CHECK (destino IN ('CUSTODIA','RECEPCION','ANALISIS','EXPORTACIONES')),
    fecha_utc INTEGER NOT NULL CHECK (fecha_utc > 0),
    PRIMARY KEY (withdrawal_id,destino)
) STRICT;

CREATE VIEW bloqueos AS
SELECT DISTINCT m.relationship_id FROM miembros m JOIN retiradas r USING(person_id)
WHERE r.relationship_id IS NULL OR r.relationship_id = m.relationship_id;

CREATE TRIGGER validar_miembro BEFORE INSERT ON miembros
WHEN NOT EXISTS (
    SELECT 1 FROM episodios JOIN pares USING(pair_id)
    WHERE relationship_id = NEW.relationship_id AND NEW.person_id IN (person_a_id,person_b_id))
    OR EXISTS (SELECT 1 FROM retiradas WHERE person_id = NEW.person_id AND relationship_id IS NULL)
    OR EXISTS (SELECT 1 FROM miembros WHERE person_id = NEW.person_id AND role_hm <> NEW.role_hm)
BEGIN SELECT RAISE(ABORT,'Membresía incompatible'); END;

CREATE TRIGGER validar_invitacion BEFORE INSERT ON invitaciones
WHEN (SELECT count(*) FROM miembros WHERE relationship_id = NEW.relationship_id) <> 2
    OR NEW.relationship_id IN (SELECT relationship_id FROM bloqueos)
    OR NEW.revocada_utc IS NOT NULL
BEGIN SELECT RAISE(ABORT,'Episodio no habilitado'); END;

CREATE TRIGGER solo_revocar BEFORE UPDATE ON invitaciones
WHEN OLD.revocada_utc IS NOT NULL OR NEW.revocada_utc IS NULL
    OR NEW.invitation_id <> OLD.invitation_id OR NEW.person_id <> OLD.person_id
    OR NEW.relationship_id <> OLD.relationship_id OR NEW.huella_invitacion <> OLD.huella_invitacion
    OR NEW.emitida_utc <> OLD.emitida_utc
BEGIN SELECT RAISE(ABORT,'Transición de invitación inválida'); END;

CREATE VIEW invitaciones_abiertas AS
SELECT i.*, m.role_hm FROM invitaciones i JOIN miembros m USING(relationship_id,person_id)
WHERE i.revocada_utc IS NULL AND i.relationship_id NOT IN (SELECT relationship_id FROM bloqueos);

CREATE TRIGGER validar_evidencia BEFORE INSERT ON consentimientos
WHEN NOT EXISTS (SELECT 1 FROM invitaciones_abiertas
                  WHERE invitation_id = NEW.invitation_id AND emitida_utc <= NEW.desde)
    OR NEW.desde > CAST(strftime('%s','now') AS INTEGER)
    OR EXISTS (SELECT 1 FROM consentimientos
               WHERE invitation_id = NEW.invitation_id AND (desde > NEW.desde
                   OR (desde = NEW.desde AND decision = 0 AND NEW.decision = 1)))
BEGIN SELECT RAISE(ABORT,'Evidencia fuera de secuencia'); END;

-- Una negativa o caducidad posterior nunca reactiva un consentimiento anterior.
CREATE VIEW autorizadas AS
SELECT i.*, c.evidence_id, c.desde, c.hasta, c.version FROM invitaciones_abiertas i
JOIN consentimientos c USING(invitation_id)
WHERE c.orden = (SELECT max(orden) FROM consentimientos WHERE invitation_id = i.invitation_id)
    AND c.decision = 1 AND c.desde <= CAST(strftime('%s','now') AS INTEGER)
    AND (c.hasta IS NULL OR c.hasta > CAST(strftime('%s','now') AS INTEGER));

CREATE TRIGGER validar_envio BEFORE INSERT ON envios
WHEN NOT EXISTS (SELECT 1 FROM autorizadas WHERE invitation_id = NEW.invitation_id
                 AND evidence_id = NEW.evidence_id AND desde <= NEW.fecha_utc
                 AND (hasta IS NULL OR NEW.fecha_utc < hasta))
    OR NEW.fecha_utc > CAST(strftime('%s','now') AS INTEGER)
BEGIN SELECT RAISE(ABORT,'Envío no habilitado'); END;

CREATE TRIGGER validar_propagacion BEFORE INSERT ON propagaciones
WHEN NEW.fecha_utc < (SELECT fecha_utc FROM retiradas WHERE withdrawal_id = NEW.withdrawal_id)
BEGIN SELECT RAISE(ABORT,'Propagación fuera de secuencia'); END;

CREATE TRIGGER solo_avanzar BEFORE UPDATE ON incidencias
WHEN NEW.incident_id <> OLD.incident_id OR NEW.clave_idempotencia <> OLD.clave_idempotencia
    OR NEW.tipo <> OLD.tipo OR NEW.relationship_id IS NOT OLD.relationship_id
    OR NEW.alta_utc <> OLD.alta_utc OR OLD.estado = 'RESUELTA' OR NEW.estado = 'ACTIVA'
BEGIN SELECT RAISE(ABORT,'Transición de incidencia inválida'); END;

-- Q14 conserva el historial entero, incluso si se detectó en otro lote.
CREATE VIEW control_episodio AS
WITH por_miembro AS (
    SELECT m.relationship_id, m.role_hm, count(e.envio_id) AS n,
           count(e.envio_id) - count(a.evidence_id) AS inhabilitados
    FROM miembros m LEFT JOIN invitaciones i USING(relationship_id,person_id)
    LEFT JOIN envios e USING(invitation_id)
    LEFT JOIN autorizadas a ON a.invitation_id = e.invitation_id AND a.evidence_id = e.evidence_id
    GROUP BY m.relationship_id,m.role_hm
)
SELECT ep.relationship_id, sum(n) AS total_envios,
    CASE WHEN ep.relationship_id IN (SELECT relationship_id FROM bloqueos) THEN 'RETIRADA'
         WHEN (SELECT count(*) FROM episodios e WHERE e.pair_id = ep.pair_id) > 1 THEN 'REVISION_Q14'
         WHEN max(n) > 1 OR sum(inhabilitados) > 0 OR EXISTS (
             SELECT 1 FROM incidencias x WHERE x.relationship_id = ep.relationship_id
             AND x.estado <> 'RESUELTA') THEN 'REVISION'
         WHEN min(n) = 1 THEN 'CANDIDATA_CONDICIONAL'
         WHEN sum(n) = 1 THEN 'FALTA_INFORME'
         ELSE 'SIN_ENVIOS' END AS estado
FROM episodios ep JOIN por_miembro USING(relationship_id) GROUP BY ep.relationship_id;

-- Impedir modificaciones destructivas desde conexiones ordinarias.
CREATE TRIGGER conservar_personas BEFORE DELETE ON personas
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_personas BEFORE UPDATE ON personas
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
CREATE TRIGGER conservar_pares BEFORE DELETE ON pares
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_pares BEFORE UPDATE ON pares
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
CREATE TRIGGER conservar_episodios BEFORE DELETE ON episodios
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_episodios BEFORE UPDATE ON episodios
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
CREATE TRIGGER conservar_miembros BEFORE DELETE ON miembros
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_miembros BEFORE UPDATE ON miembros
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
CREATE TRIGGER conservar_invitaciones BEFORE DELETE ON invitaciones
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER conservar_consentimientos BEFORE DELETE ON consentimientos
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_consentimientos BEFORE UPDATE ON consentimientos
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
CREATE TRIGGER conservar_envios BEFORE DELETE ON envios
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_envios BEFORE UPDATE ON envios
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
CREATE TRIGGER conservar_incidencias BEFORE DELETE ON incidencias
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER conservar_retiradas BEFORE DELETE ON retiradas
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_retiradas BEFORE UPDATE ON retiradas
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
CREATE TRIGGER conservar_propagaciones BEFORE DELETE ON propagaciones
BEGIN SELECT RAISE(ABORT,'Historial protegido'); END;
CREATE TRIGGER fijar_propagaciones BEFORE UPDATE ON propagaciones
BEGIN SELECT RAISE(ABORT,'Registro inmutable'); END;
COMMIT;
