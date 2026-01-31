from typing import Optional

from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel

import tool1_service
from util.log_utils import access_log

api_description = "Tool1 - Vehicle Specification API"
api_version = "1.0.0"
app = FastAPI(title=api_description, version=api_version)


class VehicleSpecResponse(BaseModel):
    vhno: Optional[str]
    vhcls: Optional[str]
    found: bool


@app.get(f"/tool1/")
@access_log
async def root(request: Request):
    return {"message": api_description, "version": api_version}


@app.get("/tool1/health")
@access_log
async def health_check(request: Request):
    return {"status": "healthy"}


@app.get("/tool1/vehicle-spec/vhno/{vhno}", response_model=VehicleSpecResponse, status_code=status.HTTP_200_OK)
@access_log
async def get_vehicle_spec_by_vhno(vhno: str, request: Request):
    """
    GET 방식으로 차량번호를 패스 파라미터로 받아 차종 정보를 조회합니다.
    """
    if not vhno or not vhno.strip():
        raise HTTPException(status_code=400, detail="차량번호가 필요합니다.")

    try:
        vhcls = tool1_service.service.get_vhcls_by_vhno(vhno.strip())

        return VehicleSpecResponse(
            vhno=vhno.strip(),
            vhcls=vhcls,
            found=vhcls is not None
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"서버 오류: {str(e)}")


@app.get("/tool1/vehicle-spec/vhimg/{image_file_name}", response_model=VehicleSpecResponse, status_code=status.HTTP_200_OK)
@access_log
async def get_vehicle_spec_by_vhimg(image_file_name: str, request: Request):
    """
    GET 방식으로 차량이미지 파일이름을 패스 파라미터로 받아 차종 정보를 조회합니다.
    """
    if not image_file_name:
        raise HTTPException(status_code=400, detail="이미지 파일이름이 필요합니다.")

    try:
        vhcls = tool1_service.service.get_vhcls_by_vhimg_name(image_file_name)

        return VehicleSpecResponse(
            vhno=None,
            vhcls=vhcls,
            found=vhcls is not None
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"서버 오류: {str(e)}")
