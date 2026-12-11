-- Estructura de la base hotel_posada_riscal (tablas, vistas y triggers), SIN datos.
-- Sirve para volver a crear la base vacía si se pierde la PC:
--     mysql --no-defaults -u root -p -e "CREATE DATABASE hotel_posada_riscal"
--     mysql --no-defaults -u root -p hotel_posada_riscal < base_datos/esquema.sql
-- Para actualizarlo cuando cambie la estructura:  python -m utils.backup_db --esquema
-- Los datos NO van aquí: están en los respaldos automáticos (carpeta de respaldos).
--
-- MySQL dump 10.13  Distrib 8.0.17, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: hotel_posada_riscal
-- ------------------------------------------------------
-- Server version	8.0.17

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Temporary view structure for view `entradas_dia`
--

DROP TABLE IF EXISTS `entradas_dia`;
/*!50001 DROP VIEW IF EXISTS `entradas_dia`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `entradas_dia` AS SELECT 
 1 AS `Num_habitacion`,
 1 AS `Responsable`,
 1 AS `Costo`,
 1 AS `Fecha_salida`,
 1 AS `Cantidad_noches`,
 1 AS `Grupo`,
 1 AS `Observaciones`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `estado_hotel`
--

DROP TABLE IF EXISTS `estado_hotel`;
/*!50001 DROP VIEW IF EXISTS `estado_hotel`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `estado_hotel` AS SELECT 
 1 AS `Id_huesped`,
 1 AS `Num_habitacion`,
 1 AS `Id_reservacion`,
 1 AS `Nombre_grupo`,
 1 AS `Responsable`,
 1 AS `Costo_total`,
 1 AS `Fecha_entrada`,
 1 AS `Fecha_salida`,
 1 AS `Observaciones`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `grupos`
--

DROP TABLE IF EXISTS `grupos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `grupos` (
  `Nombre_grupo` varchar(30) NOT NULL,
  `Responsable` varchar(30) NOT NULL,
  PRIMARY KEY (`Nombre_grupo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `habitaciones`
--

DROP TABLE IF EXISTS `habitaciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `habitaciones` (
  `Num_habitacion` int(11) NOT NULL,
  `Tipo_habitacion` varchar(20) DEFAULT NULL,
  `Disponibilidad` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`Num_habitacion`),
  KEY `Tipo_habitacion` (`Tipo_habitacion`),
  CONSTRAINT `habitaciones_ibfk_1` FOREIGN KEY (`Tipo_habitacion`) REFERENCES `tipo_habitacion` (`Tipo_habitacion`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Temporary view structure for view `habitaciones_disponibles`
--

DROP TABLE IF EXISTS `habitaciones_disponibles`;
/*!50001 DROP VIEW IF EXISTS `habitaciones_disponibles`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `habitaciones_disponibles` AS SELECT 
 1 AS `num_habitacion`,
 1 AS `tipo_habitacion`,
 1 AS `costo_noche`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `historial_registros`
--

DROP TABLE IF EXISTS `historial_registros`;
/*!50001 DROP VIEW IF EXISTS `historial_registros`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `historial_registros` AS SELECT 
 1 AS `Id_reservacion`,
 1 AS `Num_habitacion`,
 1 AS `Responsable`,
 1 AS `Tipo_habitacion`,
 1 AS `Costo_total`,
 1 AS `Deposito`,
 1 AS `Fecha_entrada`,
 1 AS `Fecha_salida`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `historial_salidas`
--

DROP TABLE IF EXISTS `historial_salidas`;
/*!50001 DROP VIEW IF EXISTS `historial_salidas`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `historial_salidas` AS SELECT 
 1 AS `Id_reservacion`,
 1 AS `Num_habitacion`,
 1 AS `Responsable`,
 1 AS `Llaves`,
 1 AS `Toallas`,
 1 AS `Controles`,
 1 AS `Observaciones`,
 1 AS `cobro_adi`,
 1 AS `Fecha`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `huespedes`
--

DROP TABLE IF EXISTS `huespedes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `huespedes` (
  `Id_huesped` int(11) NOT NULL AUTO_INCREMENT,
  `Nombre` varchar(50) NOT NULL,
  `Email` varchar(30) DEFAULT NULL,
  `Telefono` varchar(15) DEFAULT NULL,
  `Numero_matricula` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`Id_huesped`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Temporary view structure for view `info_grupo`
--

DROP TABLE IF EXISTS `info_grupo`;
/*!50001 DROP VIEW IF EXISTS `info_grupo`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `info_grupo` AS SELECT 
 1 AS `Tipo_habitacion`,
 1 AS `Costo_noche`,
 1 AS `Cantidad`,
 1 AS `Subtotal_por_tipo`,
 1 AS `Habitaciones_por_tipo`,
 1 AS `Nombre_grupo`,
 1 AS `Responsable`,
 1 AS `Subtotal_general`,
 1 AS `Deposito_total`,
 1 AS `Saldo_total`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `observaciones_estado_habitaciones`
--

DROP TABLE IF EXISTS `observaciones_estado_habitaciones`;
/*!50001 DROP VIEW IF EXISTS `observaciones_estado_habitaciones`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `observaciones_estado_habitaciones` AS SELECT 
 1 AS `Fecha`,
 1 AS `Num_habitacion`,
 1 AS `Observaciones`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `registro_pagos`
--

DROP TABLE IF EXISTS `registro_pagos`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `registro_pagos` (
  `Id_pago` int(11) NOT NULL AUTO_INCREMENT,
  `Id_reservacion` int(11) DEFAULT NULL,
  `Deposito` decimal(10,2) NOT NULL,
  `Monto_Restante` decimal(10,2) DEFAULT NULL,
  `Fecha_pago` date NOT NULL,
  PRIMARY KEY (`Id_pago`),
  KEY `Id_reservacion` (`Id_reservacion`),
  CONSTRAINT `registro_pagos_ibfk_1` FOREIGN KEY (`Id_reservacion`) REFERENCES `reservaciones` (`Id_reservacion`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = '' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `After_Insert_RegistroPagos` BEFORE INSERT ON `registro_pagos` FOR EACH ROW BEGIN
    DECLARE v_CostoTotal DECIMAL(10,2);
    SELECT Costo_total INTO v_CostoTotal 
    FROM Reservaciones 
    WHERE Id_reservacion = NEW.Id_reservacion;
    SET NEW.Monto_Restante = v_CostoTotal - NEW.Deposito;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `reportes_habitaciones`
--

DROP TABLE IF EXISTS `reportes_habitaciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reportes_habitaciones` (
  `Num_habitacion` int(11) DEFAULT NULL,
  `Fecha` date NOT NULL,
  `Habitaciones_ocupadas` tinyint(1) DEFAULT '0',
  `Habitaciones_cambio` tinyint(1) DEFAULT '0',
  `Habitaciones_vacias` tinyint(1) DEFAULT '0',
  `Habitaciones_salida` tinyint(1) DEFAULT '0',
  `Observaciones` text,
  UNIQUE KEY `unico_reporte_habitacion_fecha` (`Num_habitacion`,`Fecha`),
  KEY `Num_habitacion` (`Num_habitacion`),
  CONSTRAINT `reportes_habitaciones_ibfk_1` FOREIGN KEY (`Num_habitacion`) REFERENCES `habitaciones` (`Num_habitacion`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `reservaciones`
--

DROP TABLE IF EXISTS `reservaciones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `reservaciones` (
  `Id_reservacion` int(11) NOT NULL AUTO_INCREMENT,
  `Nombre_grupo` varchar(30) DEFAULT NULL,
  `Id_huesped` int(11) DEFAULT NULL,
  `Num_habitacion` int(11) DEFAULT NULL,
  `Fecha_entrada` date NOT NULL,
  `Fecha_salida` date NOT NULL,
  `Numero_adultos` smallint(5) NOT NULL,
  `Numero_ninos` smallint(5) NOT NULL,
  `Cantidad_noches` smallint(5) NOT NULL,
  `Costo_Habitacion` int(11) NOT NULL,
  `Costo_total` decimal(10,2) NOT NULL,
  `Deposito` decimal(10,2) NOT NULL,
  `Cantidad_toallas` smallint(5) DEFAULT NULL,
  `Observaciones` text,
  PRIMARY KEY (`Id_reservacion`),
  KEY `Nombre_grupo` (`Nombre_grupo`),
  KEY `Num_habitacion` (`Num_habitacion`),
  KEY `reservaciones_ibfk_2` (`Id_huesped`),
  CONSTRAINT `reservaciones_ibfk_1` FOREIGN KEY (`Nombre_grupo`) REFERENCES `grupos` (`Nombre_grupo`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `reservaciones_ibfk_2` FOREIGN KEY (`Id_huesped`) REFERENCES `huespedes` (`Id_huesped`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `reservaciones_ibfk_3` FOREIGN KEY (`Num_habitacion`) REFERENCES `habitaciones` (`Num_habitacion`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = '' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `After_Insert_Update_Reservacion` BEFORE INSERT ON `reservaciones` FOR EACH ROW BEGIN
    SET NEW.Costo_total = NEW.Costo_Habitacion * NEW.Cantidad_noches;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = '' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `Trg_Actualizar_Disponibilidad_Reservacion` AFTER INSERT ON `reservaciones` FOR EACH ROW BEGIN
    UPDATE Habitaciones
    SET Disponibilidad = FALSE
    WHERE Num_habitacion = NEW.Num_habitacion;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = '' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `Trg_AfterDelete_Reservacion_ActualizarDisponibilidad` AFTER DELETE ON `reservaciones` FOR EACH ROW BEGIN
    UPDATE Habitaciones
    SET Disponibilidad = TRUE
    WHERE Num_habitacion = OLD.Num_habitacion;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Temporary view structure for view `reservaciones_por_fecha`
--

DROP TABLE IF EXISTS `reservaciones_por_fecha`;
/*!50001 DROP VIEW IF EXISTS `reservaciones_por_fecha`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `reservaciones_por_fecha` AS SELECT 
 1 AS `Id_reservacion`,
 1 AS `Num_habitacion`,
 1 AS `Responsable`,
 1 AS `Tipo_habitacion`,
 1 AS `Nombre_grupo`,
 1 AS `Fecha_entrada`,
 1 AS `Fecha_salida`,
 1 AS `Costo_total`,
 1 AS `Observaciones`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `resumen_estado_habitaciones`
--

DROP TABLE IF EXISTS `resumen_estado_habitaciones`;
/*!50001 DROP VIEW IF EXISTS `resumen_estado_habitaciones`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `resumen_estado_habitaciones` AS SELECT 
 1 AS `Fecha`,
 1 AS `Estado`,
 1 AS `Numero_Habitaciones`,
 1 AS `Total_Habitaciones`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `salidas`
--

DROP TABLE IF EXISTS `salidas`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `salidas` (
  `Id_reservacion` int(11) DEFAULT NULL,
  `No_habitacion` int(11) DEFAULT NULL,
  `Llaves` tinyint(1) DEFAULT '0',
  `Toallas` smallint(6) DEFAULT '0',
  `Controles` smallint(6) DEFAULT '0',
  `Observaciones` text,
  `Fecha` date NOT NULL,
  `cobro_adi` decimal(10,2) DEFAULT NULL,
  KEY `Id_reservacion` (`Id_reservacion`),
  CONSTRAINT `salidas_ibfk_1` FOREIGN KEY (`Id_reservacion`) REFERENCES `reservaciones` (`Id_reservacion`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = '' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `Trg_Actualizar_Disponibilidad_Salidas` AFTER INSERT ON `salidas` FOR EACH ROW BEGIN
    UPDATE Habitaciones
    SET Disponibilidad = TRUE
    WHERE Num_habitacion = (
        SELECT Num_habitacion FROM Reservaciones 
        WHERE Id_reservacion = NEW.Id_reservacion
    );
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Temporary view structure for view `salidas_dia`
--

DROP TABLE IF EXISTS `salidas_dia`;
/*!50001 DROP VIEW IF EXISTS `salidas_dia`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `salidas_dia` AS SELECT 
 1 AS `Num_habitacion`,
 1 AS `Responsable`,
 1 AS `Costo`,
 1 AS `Fecha_entrada`,
 1 AS `Cantidad_noches`,
 1 AS `Grupo`,
 1 AS `Observaciones`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `salidas_dia_info`
--

DROP TABLE IF EXISTS `salidas_dia_info`;
/*!50001 DROP VIEW IF EXISTS `salidas_dia_info`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `salidas_dia_info` AS SELECT 
 1 AS `id_reservacion`,
 1 AS `no_habitacion`,
 1 AS `responsable`,
 1 AS `grupo`,
 1 AS `Tipo_habitacion`,
 1 AS `costo`,
 1 AS `toallas`,
 1 AS `Fecha_entrada`,
 1 AS `Fecha_salida`*/;
SET character_set_client = @saved_cs_client;

--
-- Table structure for table `tipo_habitacion`
--

DROP TABLE IF EXISTS `tipo_habitacion`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tipo_habitacion` (
  `Tipo_habitacion` varchar(20) NOT NULL,
  `Costo_noche` decimal(10,2) NOT NULL,
  `Descripcion` text,
  `Numero_huespedes` int(11) DEFAULT NULL,
  PRIMARY KEY (`Tipo_habitacion`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping routines for database 'hotel_posada_riscal'
--

--
-- Final view structure for view `entradas_dia`
--

/*!50001 DROP VIEW IF EXISTS `entradas_dia`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `entradas_dia` AS select `r`.`Num_habitacion` AS `Num_habitacion`,`h`.`Nombre` AS `Responsable`,`r`.`Costo_total` AS `Costo`,`r`.`Fecha_salida` AS `Fecha_salida`,`r`.`Cantidad_noches` AS `Cantidad_noches`,`r`.`Nombre_grupo` AS `Grupo`,`r`.`Observaciones` AS `Observaciones` from (`reservaciones` `r` join `huespedes` `h` on((`r`.`Id_huesped` = `h`.`Id_huesped`))) where (`r`.`Fecha_entrada` = curdate()) order by `r`.`Num_habitacion` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `estado_hotel`
--

/*!50001 DROP VIEW IF EXISTS `estado_hotel`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `estado_hotel` AS select `r`.`Id_huesped` AS `Id_huesped`,`h`.`Num_habitacion` AS `Num_habitacion`,`r`.`Id_reservacion` AS `Id_reservacion`,`r`.`Nombre_grupo` AS `Nombre_grupo`,`hu`.`Nombre` AS `Responsable`,`r`.`Costo_total` AS `Costo_total`,`r`.`Fecha_entrada` AS `Fecha_entrada`,`r`.`Fecha_salida` AS `Fecha_salida`,`r`.`Observaciones` AS `Observaciones` from ((`habitaciones` `h` left join (select `r`.`Id_reservacion` AS `Id_reservacion`,`r`.`Nombre_grupo` AS `Nombre_grupo`,`r`.`Id_huesped` AS `Id_huesped`,`r`.`Num_habitacion` AS `Num_habitacion`,`r`.`Fecha_entrada` AS `Fecha_entrada`,`r`.`Fecha_salida` AS `Fecha_salida`,`r`.`Numero_adultos` AS `Numero_adultos`,`r`.`Numero_ninos` AS `Numero_ninos`,`r`.`Cantidad_noches` AS `Cantidad_noches`,`r`.`Costo_Habitacion` AS `Costo_Habitacion`,`r`.`Costo_total` AS `Costo_total`,`r`.`Deposito` AS `Deposito`,`r`.`Cantidad_toallas` AS `Cantidad_toallas`,`r`.`Observaciones` AS `Observaciones` from (`reservaciones` `r` left join `salidas` `s` on((`r`.`Id_reservacion` = `s`.`Id_reservacion`))) where ((`s`.`Id_reservacion` is null) and ((curdate() between `r`.`Fecha_entrada` and `r`.`Fecha_salida`) or (curdate() > `r`.`Fecha_salida`)))) `r` on((`h`.`Num_habitacion` = `r`.`Num_habitacion`))) left join `huespedes` `hu` on((`r`.`Id_huesped` = `hu`.`Id_huesped`))) order by `h`.`Num_habitacion` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `habitaciones_disponibles`
--

/*!50001 DROP VIEW IF EXISTS `habitaciones_disponibles`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `habitaciones_disponibles` AS select `h`.`Num_habitacion` AS `num_habitacion`,`h`.`Tipo_habitacion` AS `tipo_habitacion`,`t`.`Costo_noche` AS `costo_noche` from (`habitaciones` `h` join `tipo_habitacion` `t` on((`h`.`Tipo_habitacion` = `t`.`Tipo_habitacion`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `historial_registros`
--

/*!50001 DROP VIEW IF EXISTS `historial_registros`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `historial_registros` AS select `r`.`Id_reservacion` AS `Id_reservacion`,`r`.`Num_habitacion` AS `Num_habitacion`,`h`.`Nombre` AS `Responsable`,`ha`.`Tipo_habitacion` AS `Tipo_habitacion`,`r`.`Costo_total` AS `Costo_total`,`r`.`Deposito` AS `Deposito`,`r`.`Fecha_entrada` AS `Fecha_entrada`,`r`.`Fecha_salida` AS `Fecha_salida` from ((`reservaciones` `r` join `huespedes` `h` on((`r`.`Id_huesped` = `h`.`Id_huesped`))) join `habitaciones` `ha` on((`r`.`Num_habitacion` = `ha`.`Num_habitacion`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `historial_salidas`
--

/*!50001 DROP VIEW IF EXISTS `historial_salidas`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `historial_salidas` AS select `r`.`Id_reservacion` AS `Id_reservacion`,`s`.`No_habitacion` AS `Num_habitacion`,`h`.`Nombre` AS `Responsable`,`s`.`Llaves` AS `Llaves`,`s`.`Toallas` AS `Toallas`,`s`.`Controles` AS `Controles`,`s`.`Observaciones` AS `Observaciones`,`s`.`cobro_adi` AS `cobro_adi`,`s`.`Fecha` AS `Fecha` from ((`salidas` `s` join `reservaciones` `r` on((`s`.`Id_reservacion` = `r`.`Id_reservacion`))) join `huespedes` `h` on((`r`.`Id_huesped` = `h`.`Id_huesped`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `info_grupo`
--

/*!50001 DROP VIEW IF EXISTS `info_grupo`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `info_grupo` AS select `th`.`Tipo_habitacion` AS `Tipo_habitacion`,`th`.`Costo_noche` AS `Costo_noche`,count(`r`.`Id_reservacion`) AS `Cantidad`,(`th`.`Costo_noche` * count(`r`.`Id_reservacion`)) AS `Subtotal_por_tipo`,group_concat(`r`.`Num_habitacion` order by `r`.`Num_habitacion` ASC separator ',') AS `Habitaciones_por_tipo`,`g`.`Nombre_grupo` AS `Nombre_grupo`,`g`.`Responsable` AS `Responsable`,(select sum(`r2`.`Costo_total`) from `reservaciones` `r2` where (`r2`.`Nombre_grupo` = `g`.`Nombre_grupo`)) AS `Subtotal_general`,(select sum(`r2`.`Deposito`) from `reservaciones` `r2` where (`r2`.`Nombre_grupo` = `g`.`Nombre_grupo`)) AS `Deposito_total`,(select sum((`r2`.`Costo_total` - `r2`.`Deposito`)) from `reservaciones` `r2` where (`r2`.`Nombre_grupo` = `g`.`Nombre_grupo`)) AS `Saldo_total` from (((`reservaciones` `r` join `grupos` `g` on((`r`.`Nombre_grupo` = `g`.`Nombre_grupo`))) join `habitaciones` `h` on((`r`.`Num_habitacion` = `h`.`Num_habitacion`))) join `tipo_habitacion` `th` on((`h`.`Tipo_habitacion` = `th`.`Tipo_habitacion`))) group by `g`.`Nombre_grupo`,`g`.`Responsable`,`th`.`Tipo_habitacion`,`th`.`Costo_noche` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `observaciones_estado_habitaciones`
--

/*!50001 DROP VIEW IF EXISTS `observaciones_estado_habitaciones`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `observaciones_estado_habitaciones` AS select `reportes_habitaciones`.`Fecha` AS `Fecha`,`reportes_habitaciones`.`Num_habitacion` AS `Num_habitacion`,`reportes_habitaciones`.`Observaciones` AS `Observaciones` from `reportes_habitaciones` where ((`reportes_habitaciones`.`Observaciones` is not null) and (`reportes_habitaciones`.`Observaciones` <> '')) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `reservaciones_por_fecha`
--

/*!50001 DROP VIEW IF EXISTS `reservaciones_por_fecha`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `reservaciones_por_fecha` AS select `r`.`Id_reservacion` AS `Id_reservacion`,`r`.`Num_habitacion` AS `Num_habitacion`,`h`.`Nombre` AS `Responsable`,`th`.`Tipo_habitacion` AS `Tipo_habitacion`,`r`.`Nombre_grupo` AS `Nombre_grupo`,`r`.`Fecha_entrada` AS `Fecha_entrada`,`r`.`Fecha_salida` AS `Fecha_salida`,`r`.`Costo_total` AS `Costo_total`,`r`.`Observaciones` AS `Observaciones` from (((`reservaciones` `r` join `huespedes` `h` on((`r`.`Id_huesped` = `h`.`Id_huesped`))) join `habitaciones` `hab` on((`r`.`Num_habitacion` = `hab`.`Num_habitacion`))) join `tipo_habitacion` `th` on((`hab`.`Tipo_habitacion` = `th`.`Tipo_habitacion`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `resumen_estado_habitaciones`
--

/*!50001 DROP VIEW IF EXISTS `resumen_estado_habitaciones`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `resumen_estado_habitaciones` AS select `reportes_habitaciones`.`Fecha` AS `Fecha`,'Ocupadas' AS `Estado`,group_concat(`reportes_habitaciones`.`Num_habitacion` order by `reportes_habitaciones`.`Num_habitacion` ASC separator ',') AS `Numero_Habitaciones`,count(0) AS `Total_Habitaciones` from `reportes_habitaciones` where (`reportes_habitaciones`.`Habitaciones_ocupadas` = true) group by `reportes_habitaciones`.`Fecha` union select `reportes_habitaciones`.`Fecha` AS `Fecha`,'Cambio' AS `Estado`,group_concat(`reportes_habitaciones`.`Num_habitacion` order by `reportes_habitaciones`.`Num_habitacion` ASC separator ',') AS `Numero_Habitaciones`,count(0) AS `Total_Habitaciones` from `reportes_habitaciones` where (`reportes_habitaciones`.`Habitaciones_cambio` = true) group by `reportes_habitaciones`.`Fecha` union select `reportes_habitaciones`.`Fecha` AS `Fecha`,'Vacías' AS `Estado`,group_concat(`reportes_habitaciones`.`Num_habitacion` order by `reportes_habitaciones`.`Num_habitacion` ASC separator ',') AS `Numero_Habitaciones`,count(0) AS `Total_Habitaciones` from `reportes_habitaciones` where (`reportes_habitaciones`.`Habitaciones_vacias` = true) group by `reportes_habitaciones`.`Fecha` union select `reportes_habitaciones`.`Fecha` AS `Fecha`,'Salida' AS `Estado`,group_concat(`reportes_habitaciones`.`Num_habitacion` order by `reportes_habitaciones`.`Num_habitacion` ASC separator ',') AS `Numero_Habitaciones`,count(0) AS `Total_Habitaciones` from `reportes_habitaciones` where (`reportes_habitaciones`.`Habitaciones_salida` = true) group by `reportes_habitaciones`.`Fecha` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `salidas_dia`
--

/*!50001 DROP VIEW IF EXISTS `salidas_dia`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `salidas_dia` AS select `r`.`Num_habitacion` AS `Num_habitacion`,`h`.`Nombre` AS `Responsable`,`r`.`Costo_total` AS `Costo`,`r`.`Fecha_entrada` AS `Fecha_entrada`,`r`.`Cantidad_noches` AS `Cantidad_noches`,`r`.`Nombre_grupo` AS `Grupo`,`s`.`Observaciones` AS `Observaciones` from ((`salidas` `s` join `reservaciones` `r` on((`s`.`Id_reservacion` = `r`.`Id_reservacion`))) join `huespedes` `h` on((`r`.`Id_huesped` = `h`.`Id_huesped`))) where (`s`.`Fecha` = curdate()) order by `r`.`Num_habitacion` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `salidas_dia_info`
--

/*!50001 DROP VIEW IF EXISTS `salidas_dia_info`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `salidas_dia_info` AS select `r`.`Id_reservacion` AS `id_reservacion`,`r`.`Num_habitacion` AS `no_habitacion`,`h`.`Nombre` AS `responsable`,`r`.`Nombre_grupo` AS `grupo`,`th`.`Tipo_habitacion` AS `Tipo_habitacion`,`th`.`Costo_noche` AS `costo`,`r`.`Cantidad_toallas` AS `toallas`,`r`.`Fecha_entrada` AS `Fecha_entrada`,`r`.`Fecha_salida` AS `Fecha_salida` from ((((`reservaciones` `r` join `huespedes` `h` on((`r`.`Id_huesped` = `h`.`Id_huesped`))) join `habitaciones` `hab` on((`r`.`Num_habitacion` = `hab`.`Num_habitacion`))) join `tipo_habitacion` `th` on((`hab`.`Tipo_habitacion` = `th`.`Tipo_habitacion`))) left join `salidas` `s` on((`r`.`Id_reservacion` = `s`.`Id_reservacion`))) where ((`r`.`Fecha_salida` <= curdate()) and (`s`.`Id_reservacion` is null)) order by `r`.`Num_habitacion` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-20 21:31:22
