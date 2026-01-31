CREATE TABLE t_iima_pctr_rrecg_img01p1 (
    WORK_DATES date NOT NULL COMMENT '근무일자',
    TOLOF_CD varchar(4) NOT NULL COMMENT '영업소코드',
    WORK_NO varchar(4) NOT NULL COMMENT '근무번호',
    VHCL_PROS_NO int(8) NOT NULL COMMENT '차량처리번호',
    VHCL_FRSD_PCTR_IMG mediumblob NULL DEFAULT '' COMMENT '차량전면영상이미지',
    VHCL_BKSD_PCTR_IMG mediumblob NULL DEFAULT '' COMMENT '차량후면영상이미지',
    VHCL_DTRM_PCTR_IMG mediumblob NULL DEFAULT '' COMMENT '차량확정영상이미지',
    VHNP_FRSD_PCTR_IMG mediumblob NULL DEFAULT '' COMMENT '차량번호판전면영상이미지',
    VHNP_BKSD_PCTR_IMG mediumblob NULL DEFAULT '' COMMENT '차량번호판후면영상이미지',
    VHNP_DTRM_PCTR_IMG mediumblob NULL DEFAULT '' COMMENT '차량번호판확정영상이미지',
    FSTTM_RGST_DTTM datetime NOT NULL COMMENT '최초등록일시',
    FSTTM_RGSR_ID varchar(30) NOT NULL COMMENT '최초등록자ID',
    LSTTM_ALTR_DTTM datetime NOT NULL COMMENT '최종수정일시',
    LSTTM_MODFR_ID varchar(30) NOT NULL COMMENT '최종수정자ID',
    PRIMARY KEY (WORK_DATES, TOLOF_CD, WORK_NO, VHCL_PROS_NO),
    KEY idx_fsttm_rgst_dttm (FSTTM_RGST_DTTM)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;