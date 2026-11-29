SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS categorias (
    id_categoria BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(60) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_categoria),
    UNIQUE KEY uq_categorias_nombre (nombre)
) ENGINE=InnoDB;

INSERT IGNORE INTO categorias (nombre)
SELECT DISTINCT TRIM(categoria) FROM productos WHERE TRIM(categoria) <> '';

INSERT INTO productos (codigo, nombre, descripcion, categoria, precio_base, stock, stock_minimo)
VALUES
('LAP-002', 'Laptop oficina 14 de 8 GB', 'Equipo portátil con 8 GB RAM y SSD de 256 GB para tareas de oficina.', 'Laptops', 1850.00, 1, 6),
('LAP-003', 'Laptop empresarial 15 de 16 GB', 'Pantalla de 15 pulgadas, 16 GB RAM y SSD de 512 GB.', 'Laptops', 2950.00, 2, 6),
('LAP-004', 'Laptop ultraligera 13', 'Equipo compacto de 13 pulgadas con 16 GB RAM para trabajo móvil.', 'Laptops', 3250.00, 3, 6),
('LAP-005', 'Laptop de diseño 16', 'Portátil de 16 pulgadas con 32 GB RAM y SSD de 1 TB.', 'Laptops', 4850.00, 4, 6),
('LAP-006', 'Laptop profesional 15 de 32 GB', 'Equipo de alto rendimiento para análisis y trabajo multitarea.', 'Laptops', 4150.00, 5, 6),
('MON-002', 'Monitor QHD 27', 'Monitor de 27 pulgadas con resolución QHD y conexiones HDMI y DisplayPort.', 'Monitores', 1190.00, 1, 6),
('MON-003', 'Monitor IPS 22', 'Monitor Full HD de 22 pulgadas con panel IPS para puestos de oficina.', 'Monitores', 540.00, 2, 6),
('MON-004', 'Monitor ultrawide 29', 'Pantalla panorámica de 29 pulgadas para trabajar con varias ventanas.', 'Monitores', 1390.00, 3, 6),
('MON-005', 'Monitor portátil 15.6', 'Pantalla auxiliar portátil con conexión USB-C para laptops.', 'Monitores', 790.00, 4, 6),
('MON-006', 'Monitor ergonómico 24', 'Monitor IPS de 24 pulgadas con ajuste de altura y rotación.', 'Monitores', 850.00, 5, 6),
('ACC-001', 'Mouse vertical inalámbrico', 'Mouse ergonómico vertical con receptor USB y botones laterales.', 'Accesorios', 125.00, 1, 6),
('ACC-002', 'Teclado mecánico compacto', 'Teclado mecánico de formato compacto con conexión USB.', 'Accesorios', 225.00, 2, 6),
('ACC-003', 'Hub USB-C de 7 puertos', 'Adaptador multipuerto con HDMI, USB y lector de tarjetas.', 'Accesorios', 185.00, 3, 6),
('ACC-004', 'Base ajustable para laptop', 'Soporte de aluminio regulable para mejorar la posición del equipo.', 'Accesorios', 95.00, 4, 6),
('ACC-005', 'Audífonos de oficina con cancelación de ruido', 'Auriculares USB con micrófono para llamadas y reuniones.', 'Accesorios', 285.00, 5, 6),
('RED-001', 'Router Wi-Fi 6 empresarial', 'Router de doble banda con Wi-Fi 6 para pequeñas oficinas.', 'Redes', 590.00, 1, 6),
('RED-002', 'Switch Gigabit de 16 puertos', 'Switch de escritorio Gigabit para ampliar conexiones de red.', 'Redes', 430.00, 2, 6),
('RED-003', 'Punto de acceso Wi-Fi 6', 'Punto de acceso de montaje en techo con alimentación PoE.', 'Redes', 520.00, 3, 6),
('RED-004', 'Kit de red Cat 6', 'Conjunto de cables y conectores Cat 6 para puestos de trabajo.', 'Redes', 115.00, 4, 6),
('RED-005', 'Adaptador de red USB-C Gigabit', 'Adaptador Ethernet Gigabit para equipos con puerto USB-C.', 'Redes', 85.00, 5, 6),
('IMP-002', 'Impresora láser monocromática', 'Impresora de oficina para documentos en blanco y negro.', 'Impresoras', 690.00, 1, 6),
('IMP-003', 'Impresora multifuncional Wi-Fi', 'Impresión, escaneo y copia con conexión inalámbrica.', 'Impresoras', 1090.00, 2, 6),
('IMP-004', 'Impresora de tinta continua', 'Equipo con depósitos recargables para impresión frecuente.', 'Impresoras', 1290.00, 3, 6),
('IMP-005', 'Impresora térmica de comprobantes', 'Impresora térmica de 80 mm para comprobantes de venta.', 'Impresoras', 390.00, 4, 6),
('IMP-006', 'Impresora de etiquetas de escritorio', 'Equipo para imprimir etiquetas de productos y envíos.', 'Impresoras', 550.00, 5, 6),
('ALM-001', 'Unidad SSD NVMe de 500 GB', 'Unidad interna M.2 NVMe para mejorar el rendimiento del equipo.', 'Almacenamiento', 185.00, 1, 6),
('ALM-002', 'Unidad SSD NVMe de 1 TB', 'Almacenamiento interno M.2 NVMe de 1 TB.', 'Almacenamiento', 345.00, 2, 6),
('ALM-003', 'Disco externo USB de 2 TB', 'Disco portátil USB para respaldo de documentos y archivos.', 'Almacenamiento', 325.00, 3, 6),
('ALM-004', 'Memoria USB de 128 GB', 'Unidad flash USB 3.2 para transportar documentos de trabajo.', 'Almacenamiento', 65.00, 4, 6),
('ALM-005', 'Unidad SSD externa de 1 TB', 'Unidad portátil de estado sólido con conexión USB-C.', 'Almacenamiento', 465.00, 5, 6)
ON DUPLICATE KEY UPDATE codigo=productos.codigo;
