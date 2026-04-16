from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from app.schemas.profiles import ProfileCreate
from app.services.profile_services import create_profile,  get_profile, get_profiles, delete_profile

router = APIRouter(prefix="/api/profiles", tags=["Profiles"])

def error_response(status_code: int, message: str):
    return JSONResponse(
        status_code = status_code,
        content={
            "status": "error",
            "message": message
        }
    )

@router.post("")
async def create_profile_route(payload: ProfileCreate):
    name = payload.name

    if not name or not str(name).strip():
        return error_response(400, "Name is required")

    if not isinstance(name, str):
        return error_response(422, "Invalid type")

    try:
        result = await create_profile(name)

        if result.get("message") == "Profile already exists":
            return result

        return {
            "status": "success",
            "data": result["data"]
        }

    except ValueError as e:
        external_api = e.args[0]
        return error_response(
            502,
            f"{external_api} returned an invalid response"
        )

    except Exception:
        return error_response(500, "Internal server error")


@router.get("/{profile_id}")
async def get_profile_route(profile_id: str):
    profile = await get_profile(profile_id)

    if not profile:
        return error_response(404, "Profile not found")

    profile.pop("_id", None)
    return {
        "status": "success",
        "data": profile
    }


@router.get("")
async def get_profiles_route(
    gender: str = Query(None),
    country_id: str = Query(None),
    age_group: str = Query(None)
):
    filters = {}

    if gender:
        filters["gender"] = gender

    if country_id:
        filters["country_id"] = country_id

    if age_group:
        filters["age_group"] = age_group

    data = await get_profiles(filters)

    for item in data:
        item.pop("_id", None)

    return {
        "status": "success",
        "count": len(data),
        "data": data
    }

@router.delete("/{profile_id}", status_code=204)
async def delete_profile_route(profile_id: str):
    deleted = await delete_profile(profile_id)

    if deleted == 0:
        return error_response(404, "Profile not found")
    return
    
