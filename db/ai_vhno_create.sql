DROP TABLE IF EXISTS `t_iima_pgthr_hipas01p1`;
DROP TABLE IF EXISTS `t_iima_pctr_rrecg01p1`;
DROP TABLE IF EXISTS `t_iima_pctr_rrecg_img01p1`;
DROP TABLE IF EXISTS `t_iima_vhcl_info01m1`;
DROP TABLE IF EXISTS `t_iima_vhcl_spcc_info01m1`;
DROP TABLE IF EXISTS `t_iima_bbs_pctr`;

DROP TABLE IF EXISTS `b_agent_exec_history`;
DROP TABLE IF EXISTS `b_tool_exec_history`;
DROP TABLE IF EXISTS `b_user_info`;
DROP TABLE IF EXISTS `b_user_grp_athr_info`;

-- Korea Expressway Corporation tables
CREATE TABLE IF NOT EXISTS `t_iima_bbs_pctr` (
  `WORK_DATES` date NOT NULL COMMENT '근무일자',
  `TOLOF_CD` varchar(4) NOT NULL COMMENT '영업소코드',
  `WORK_NO` varchar(4) NOT NULL COMMENT '근무번호',
  `VHCL_PROS_NO` int(8) NOT NULL COMMENT '차량처리번호',
  `CRGW_DRCT` varchar(1) DEFAULT NULL COMMENT '차로방향',
  `VIOL_DTTM` datetime DEFAULT NULL COMMENT '위반일시',
  `VIOL_TYPE` varchar(2) DEFAULT NULL COMMENT '위반유형',
  `VIOL_CD` varchar(2) NOT NULL COMMENT '위반코드',
  `OBU_ID` varchar(16) DEFAULT NULL,
  `OBU_MAKENO` varchar(20) DEFAULT NULL COMMENT '통합ID',
  `OBU_MAKENO_CD` varchar(2) DEFAULT NULL COMMENT '통합ID적용코드',
  `GTHR_CRGW_TYPE_CD` varchar(1) DEFAULT NULL COMMENT '수집차로유형코드',
  `CRGW_RECG_FRSD_VHNO` varchar(30) DEFAULT NULL COMMENT '차로인식전면차량번호',
  `CRGW_RECG_BKSD_VHNO` varchar(30) DEFAULT NULL COMMENT '차로인식후면차량번호',
  `RPCS_FRSD_VHNO` varchar(30) DEFAULT NULL COMMENT '재인식전면차량번호',
  `RPCS_BKSD_VHNO` varchar(30) DEFAULT NULL COMMENT '재인식후면차량번호',
  `DTRM_VHNO` varchar(30) DEFAULT NULL COMMENT '확정차량번호',
  `DTRM_FRKNCR_CD` varchar(1) DEFAULT NULL COMMENT '확정차종코드',
  `VHCL_FRSD_PCTR1_IMG` mediumblob DEFAULT '' COMMENT '차량전면영상1번째이미지',
  `VHCL_BKSD_PCTR1_IMG` mediumblob DEFAULT '' COMMENT '차량후면영상1번째이미지',
  `VHCL_FRSD_PCTR2_IMG` mediumblob DEFAULT '' COMMENT '차량전면영상2번째이미지(고화질)',
  `VHCL_BKSD_PCTR2_IMG` mediumblob DEFAULT '' COMMENT '차량후면영상2번째이미지(고화질)',
  `VHNP_FRSD_PCTR_IMG` mediumblob DEFAULT '' COMMENT '차량번호판전면영상이미지',
  `VHNP_BKSD_PCTR_IMG` mediumblob DEFAULT '' COMMENT '차량번호판후면영상이미지',
  PRIMARY KEY (`WORK_DATES`,`TOLOF_CD`,`WORK_NO`,`VHCL_PROS_NO`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `t_iima_pgthr_hipas01p1` (
  `WORK_DATES` date NOT NULL COMMENT '근무일자',
  `TOLOF_CD` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '영업소코드',
  `WORK_NO` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '근무번호',
  `VHCL_PROS_NO` int NOT NULL COMMENT '차량처리번호',

  `CRGW_RECG_VHCL_NO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '차로인식차량번호',

  PRIMARY KEY (`WORK_DATES`,`TOLOF_CD`,`WORK_NO`,`VHCL_PROS_NO`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `t_iima_pctr_rrecg01p1` (
  `WORK_DATES` date NOT NULL COMMENT '근무일자',
  `TOLOF_CD` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '영업소코드',
  `WORK_NO` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '근무번호',
  `VHCL_PROS_NO` int NOT NULL COMMENT '차량처리번호',

  `CRGW_RECG_FRSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '차로인식전면차량번호',
  `CRGW_RECG_BKSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '차로인식후면차량번호',
  `RPCS_FRSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '재인식전면차량번호',
  `RPCS_BKSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '재인식후면차량번호',

  PRIMARY KEY (`WORK_DATES`,`TOLOF_CD`,`WORK_NO`,`VHCL_PROS_NO`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `t_iima_pctr_rrecg_img01p1` (
  `WORK_DATES` date NOT NULL COMMENT '근무일자',
  `TOLOF_CD` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '영업소코드',
  `WORK_NO` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '근무번호',
  `VHCL_PROS_NO` int NOT NULL COMMENT '차량처리번호',

  `VHCL_FRSD_PCTR_IMG` mediumblob COMMENT '차량전면영상이미지',
  `VHCL_BKSD_PCTR_IMG` mediumblob COMMENT '차량후면영상이미지',

  PRIMARY KEY (`WORK_DATES`,`TOLOF_CD`,`WORK_NO`,`VHCL_PROS_NO`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `t_iima_vhcl_info01m1` (
  `PROS_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '처리차량번호',

  `VHCL_SPCC_NO` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '차량제원번호',

  PRIMARY KEY (`PROS_VHNO`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `t_iima_vhcl_spcc_info01m1` (
  `CAR_SPEC_NO` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,

  `SYS_CAR_CLASS` varchar(1) COLLATE utf8mb4_unicode_ci DEFAULT NULL,

  PRIMARY KEY (`CAR_SPEC_NO`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- bamboos tables
CREATE TABLE IF NOT EXISTS `b_agent_exec_history` (
  `TR_ID` bigint(20) NOT NULL AUTO_INCREMENT COMMENT '거래ID',

  `RGST_ID` varchar(36) NOT NULL COMMENT '등록ID',
  `RGST_DTTM` datetime NOT NULL COMMENT '등록일시',
  `ALTR_DTTM` datetime NOT NULL COMMENT '수정일시',

  `STAT_VAL` varchar(30) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '상태값',
  `STAT_PROS_ID` int NOT NULL COMMENT '상태처리ID',

  `WORK_DATES` date NOT NULL COMMENT '근무일자',
  `TOLOF_CD` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '영업소코드',
  `WORK_NO` varchar(4) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '근무번호',
  `VHCL_PROS_NO` int NOT NULL COMMENT '차량처리번호',

  `CRGW_RECG_FRSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '차로인식전면차량번호',
  `CRGW_RECG_BKSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '차로인식후면차량번호',
  `RPCS_FRSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '재인식전면차량번호',
  `RPCS_BKSD_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '재인식후면차량번호',

  `RVSN_VHNO` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '보정차량번호',
  `RVSN1_FRKNCR_CD` varchar(1) DEFAULT NULL COMMENT '1번째보정차종코드',
  `RVSN2_FRKNCR_CD` varchar(1) DEFAULT NULL COMMENT '2번째보정차종코드',
  `RVSN_RSLT_CD` varchar(30) DEFAULT NULL COMMENT '보정결과코드',
  `PROS_INFO_VAL` longtext COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '처리정보값',

  PRIMARY KEY (`TR_ID`),
  KEY `IDX_RI` (`RGST_ID`),
  KEY `IDX_RD` (`RGST_DTTM`),
  KEY `IDX_WD` (`WORK_DATES`),
  KEY `IDX_WD_TOL` (`WORK_DATES`,`TOLOF_CD`),
  KEY `IDX_WD_TOL_WN` (`WORK_DATES`,`TOLOF_CD`,`WORK_NO`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


CREATE TABLE IF NOT EXISTS `b_tool_exec_history` (
  `TR_ID` bigint(20) NOT NULL AUTO_INCREMENT COMMENT '거래ID',

  `RGST_ID` varchar(36) NOT NULL COMMENT '등록ID',
  `PROS_ID` int NOT NULL COMMENT '처리ID',
  `RGST_DTTM` datetime NOT NULL COMMENT '등록일시',

  `TL_NO` varchar(10) NOT NULL COMMENT '도구번호',
  `TL_NM` varchar(100) NOT NULL COMMENT '도구이름',

  `INPUT_VAL` longtext COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '입력값',
  `OUTPUT_VAL` longtext COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '출력값',

  PRIMARY KEY (`TR_ID`),
  KEY `IDX_RI` (`RGST_ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `b_tool_exec_log` (
  `TR_ID` bigint(20) NOT NULL AUTO_INCREMENT COMMENT '거래ID',

  `RGST_ID` varchar(36) NOT NULL COMMENT '등록ID',
  `RGST_DTTM` datetime NOT NULL COMMENT '등록일시',

  `TL_NO` varchar(10) NOT NULL COMMENT '도구번호',
  `TL_NM` varchar(50) NOT NULL COMMENT '도구이름',

  `INPUT1_VAL` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '1번째입력값',
  `INPUT1_IMG_NM` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '1번째입력이미지이름',
  `OUTPUT1_VAL` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '1번째출력값',
  `OUTPUT2_VAL` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '2번째출력값',
  `OUTPUT3_VAL` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '3번째출력값',
  `OUTPUT1_IMG_NM` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '1번째출력이미지이름',
  `OUTPUT2_IMG_NM` varchar(30) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '2번째출력이미지이름',

  PRIMARY KEY (`TR_ID`),
  KEY `IDX_RI` (`RGST_ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- bamboos auth tables
CREATE TABLE `b_user_grp_athr_info` (
  `USER_GRP_ID` varchar(36) NOT NULL,
  `INFO_CRET_DTTM` datetime DEFAULT NULL,
  `INFO_ALTR_DTTM` datetime DEFAULT NULL,
  `USER_GRP_NM` varchar(30) DEFAULT NULL,
  `USER_ATHR_CD` varchar(200) DEFAULT NULL,
  `USER_ATHR_CNTN` varchar(4000) DEFAULT NULL,
  `USER_GRP_CNNC_HOUR` varchar(6) NOT NULL,
  `USER_GRP_ISTC` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`USER_GRP_ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_uca1400_ai_ci;

CREATE TABLE `b_user_info` (
  `UNQ_IDNT_ID` varchar(36) NOT NULL,
  `USER_NM` varchar(30) DEFAULT NULL,
  `USER_PSWD` varchar(255) NOT NULL,
  `USER_PSWD_CHNG_DTTM` datetime DEFAULT NULL,
  `USER_TELNO` varchar(20) DEFAULT NULL,
  `USER_EMAIL_ADDR` varchar(100) DEFAULT NULL,
  `USER_CNNC_IP_ADDR` varchar(45) DEFAULT NULL,
  `USER_LOGN_DTTM` datetime DEFAULT NULL,
  `USER_LOGN_FALR_CNT` decimal(2,0) DEFAULT NULL,
  `LOGN_TRY_ABLE_DTTM` datetime DEFAULT NULL,
  `LOGN_ABLE_DTTM` datetime DEFAULT NULL,
  `USER_RGST_DTTM` datetime DEFAULT NULL,
  `INFO_ALTR_DTTM` datetime DEFAULT NULL,
  `USER_GRP_ID` varchar(36) DEFAULT NULL,
  PRIMARY KEY (`UNQ_IDNT_ID`),
  KEY `USER_GRP_ID` (`USER_GRP_ID`),
  CONSTRAINT `b_user_info_ibfk_1` FOREIGN KEY (`USER_GRP_ID`) REFERENCES `b_user_grp_athr_info` (`USER_GRP_ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_uca1400_ai_ci;