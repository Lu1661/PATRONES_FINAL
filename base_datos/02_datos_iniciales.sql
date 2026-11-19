SET NAMES utf8mb4;

INSERT INTO pasarelas_pago (codigo, nombre, habilitada)
VALUES
    ('PAYPAL', 'PayPal', TRUE),
    ('YAPE', 'Yape', TRUE),
    ('PLIN', 'Plin', TRUE)
ON DUPLICATE KEY UPDATE nombre=VALUES(nombre);

INSERT INTO configuracion_precios (id_configuracion, estrategia, porcentaje_descuento, factor_dinamico)
VALUES (1, 'estandar', 10.00, 1.100)
ON DUPLICATE KEY UPDATE id_configuracion=id_configuracion;

INSERT INTO productos (codigo, nombre, descripcion, categoria, precio_base, stock, stock_minimo)
VALUES
    ('LAP-001', 'Laptop empresarial 14', 'Equipo de 14 pulgadas, 16 GB RAM y SSD de 512 GB.', 'Laptops', 2800.00, 18, 5),
    ('MON-001', 'Monitor IPS 24', 'Monitor Full HD con panel IPS y entrada HDMI.', 'Monitores', 620.00, 12, 4),
    ('TEC-001', 'Teclado inalámbrico', 'Teclado compacto con conexión inalámbrica.', 'Accesorios', 120.00, 20, 6),
    ('MOU-001', 'Mouse ergonómico', 'Mouse inalámbrico con diseño ergonómico.', 'Accesorios', 85.00, 9, 5),
    ('ROU-001', 'Router empresarial', 'Router doble banda para pequeñas empresas.', 'Redes', 450.00, 7, 3),
    ('CAM-001', 'Cámara web Full HD', 'Cámara 1080p con micrófono incorporado.', 'Accesorios', 190.00, 14, 4),
    ('IMP-001', 'Impresora multifuncional', 'Impresora, copiadora y escáner para oficina.', 'Impresoras', 980.00, 6, 2),
    ('SSD-001', 'Unidad SSD 1 TB', 'Unidad de estado sólido SATA de 1 TB.', 'Almacenamiento', 330.00, 11, 4),
    ('SWI-001', 'Switch de 8 puertos', 'Switch Gigabit no administrable.', 'Redes', 210.00, 8, 3),
    ('AUD-001', 'Audífonos con micrófono', 'Audífonos USB para reuniones y soporte.', 'Accesorios', 145.00, 16, 5)
ON DUPLICATE KEY UPDATE nombre=VALUES(nombre);

