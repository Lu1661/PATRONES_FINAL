SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre_usuario VARCHAR(40) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    nombre_completo VARCHAR(100) NOT NULL,
    rol ENUM('Administrador', 'Gerente', 'Contador', 'Compras', 'Vendedor') NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_usuario),
    UNIQUE KEY uq_usuarios_nombre (nombre_usuario)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS intentos_login (
    clave_intento CHAR(64) NOT NULL,
    intentos TINYINT UNSIGNED NOT NULL DEFAULT 0,
    bloqueado_hasta DATETIME NULL,
    fecha_actualizacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (clave_intento),
    KEY idx_intentos_bloqueo (bloqueado_hasta)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pasarelas_pago (
    id_pasarela BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    codigo VARCHAR(20) NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    habilitada BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_actualizacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_pasarela),
    UNIQUE KEY uq_pasarelas_codigo (codigo)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS configuracion_precios (
    id_configuracion BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    estrategia ENUM('estandar', 'descuento', 'dinamico') NOT NULL DEFAULT 'estandar',
    porcentaje_descuento DECIMAL(5,2) NOT NULL DEFAULT 10.00,
    factor_dinamico DECIMAL(6,3) NOT NULL DEFAULT 1.100,
    fecha_actualizacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_configuracion),
    CONSTRAINT chk_config_descuento CHECK (porcentaje_descuento BETWEEN 0 AND 100),
    CONSTRAINT chk_config_factor CHECK (factor_dinamico > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS productos (
    id_producto BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    codigo VARCHAR(25) NOT NULL,
    nombre VARCHAR(120) NOT NULL,
    descripcion VARCHAR(255) NOT NULL,
    categoria VARCHAR(60) NOT NULL,
    precio_base DECIMAL(12,2) NOT NULL,
    stock INT UNSIGNED NOT NULL DEFAULT 0,
    stock_minimo INT UNSIGNED NOT NULL DEFAULT 5,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_producto),
    UNIQUE KEY uq_productos_codigo (codigo),
    KEY idx_productos_busqueda (nombre, categoria),
    CONSTRAINT chk_productos_precio CHECK (precio_base > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pedidos (
    id_pedido BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    numero_pedido VARCHAR(20) NOT NULL,
    cliente VARCHAR(120) NOT NULL,
    id_producto BIGINT UNSIGNED NOT NULL,
    cantidad INT UNSIGNED NOT NULL,
    precio_unitario DECIMAL(12,2) NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL,
    descuento_porcentaje DECIMAL(5,2) NOT NULL DEFAULT 0,
    total DECIMAL(12,2) NOT NULL,
    estado ENUM('Creado', 'Procesado', 'Cancelado') NOT NULL DEFAULT 'Creado',
    pasarela_codigo VARCHAR(20) NOT NULL,
    creado_por BIGINT UNSIGNED NOT NULL,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id_pedido),
    UNIQUE KEY uq_pedidos_numero (numero_pedido),
    KEY idx_pedidos_fecha (fecha_creacion),
    CONSTRAINT fk_pedidos_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto) ON DELETE RESTRICT,
    CONSTRAINT fk_pedidos_usuario FOREIGN KEY (creado_por) REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
    CONSTRAINT fk_pedidos_pasarela FOREIGN KEY (pasarela_codigo) REFERENCES pasarelas_pago(codigo) ON UPDATE CASCADE,
    CONSTRAINT chk_pedidos_cantidad CHECK (cantidad > 0),
    CONSTRAINT chk_pedidos_totales CHECK (precio_unitario > 0 AND subtotal > 0 AND total >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS pagos (
    id_pago BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_pedido BIGINT UNSIGNED NOT NULL,
    pasarela_codigo VARCHAR(20) NOT NULL,
    referencia VARCHAR(80) NOT NULL,
    estado VARCHAR(30) NOT NULL,
    monto DECIMAL(12,2) NOT NULL,
    fecha_pago TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_pago),
    UNIQUE KEY uq_pagos_pedido (id_pedido),
    CONSTRAINT fk_pagos_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido) ON DELETE CASCADE,
    CONSTRAINT fk_pagos_pasarela FOREIGN KEY (pasarela_codigo) REFERENCES pasarelas_pago(codigo) ON UPDATE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS historial_comandos (
    id_historial BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_pedido BIGINT UNSIGNED NOT NULL,
    accion VARCHAR(40) NOT NULL,
    descripcion VARCHAR(255) NOT NULL,
    ejecutado_por BIGINT UNSIGNED NOT NULL,
    fecha_ejecucion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_historial),
    KEY idx_historial_pedido (id_pedido, fecha_ejecucion),
    CONSTRAINT fk_historial_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido) ON DELETE CASCADE,
    CONSTRAINT fk_historial_usuario FOREIGN KEY (ejecutado_por) REFERENCES usuarios(id_usuario) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS mementos_pedido (
    id_memento BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_pedido BIGINT UNSIGNED NOT NULL,
    estado_json JSON NOT NULL,
    accion_origen VARCHAR(40) NOT NULL,
    restaurado BOOLEAN NOT NULL DEFAULT FALSE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_memento),
    KEY idx_mementos_pedido (id_pedido, restaurado, fecha_creacion),
    CONSTRAINT fk_mementos_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS notificaciones (
    id_notificacion BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_producto BIGINT UNSIGNED NOT NULL,
    rol_destino ENUM('Gerente', 'Compras') NOT NULL,
    mensaje VARCHAR(255) NOT NULL,
    leida BOOLEAN NOT NULL DEFAULT FALSE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_notificacion),
    KEY idx_notificaciones_rol (rol_destino, leida, fecha_creacion),
    CONSTRAINT fk_notificaciones_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto) ON DELETE CASCADE
) ENGINE=InnoDB;

