CREATE TABLE IF NOT EXISTS intentos_login (
    clave_intento CHAR(64) NOT NULL,
    intentos TINYINT UNSIGNED NOT NULL DEFAULT 0,
    bloqueado_hasta DATETIME NULL,
    fecha_actualizacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (clave_intento),
    KEY idx_intentos_bloqueo (bloqueado_hasta)
) ENGINE=InnoDB;
