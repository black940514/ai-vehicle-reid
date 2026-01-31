CREATE TABLE t_iima_pgthr_img01p1 (
    WORK_DATES date NOT NULL COMMENT '근무일자',
    TOLOF_CD varchar(4) NOT NULL COMMENT '영업소코드',
    WORK_NO varchar(4) NOT NULL COMMENT '근무번호',
    VHCL_PROS_NO int(8) NOT NULL COMMENT '차량처리번호',
    PCTR_CLSS_CD varchar(2) NOT NULL COMMENT '영상구분코드',
    GTHR_CRGW_TYPE_CD varchar(1) NULL DEFAULT NULL COMMENT '수집차로유형코드',
    RECG_VHNO varchar(30) NULL DEFAULT NULL COMMENT '인식차량번호',
    FILE_NM varchar(200) NULL DEFAULT NULL COMMENT '파일명',
    PCTR_IMG mediumblob NULL DEFAULT NULL COMMENT '영상이미지',
    FSTTM_RGST_DTTM datetime NOT NULL COMMENT '최초등록일시',
    FSTTM_RGSR_ID varchar(30) NOT NULL COMMENT '최초등록자ID',
    LSTTM_ALTR_DTTM datetime NOT NULL COMMENT '최종수정일시',
    LSTTM_MODFR_ID varchar(30) NOT NULL COMMENT '최종수정자ID',
    PRIMARY KEY (WORK_DATES, TOLOF_CD, WORK_NO, VHCL_PROS_NO, PCTR_CLSS_CD),
    KEY idx_file_nm (FILE_NM)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;