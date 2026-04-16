import httpx
import asyncio
from datetime import datetime, timezone
from uuid6 import uuid7

from app.config.settings import settings
from app.db.mongo import profile_collection


# ---------------------------
# Helper Functions (APIs)
# ---------------------------

async def fetch_gender(name: str):
    async with httpx.AsyncClient() as client:
        res = await client.get(
            settings.GENDERIZE_API_URL,
            params={"name": name}
        )

    if res.status_code != 200:
        raise ValueError("Genderize")

    data = res.json()

    if data.get("gender") is None or data.get("count") == 0:
        raise ValueError("Genderize")

    return {
        "gender": data["gender"],
        "probability": data["probability"],
        "count": data["count"]
    }


async def fetch_age(name: str):
    async with httpx.AsyncClient() as client:
        res = await client.get(
            settings.AGIFY_API_URL,
            params={"name": name}
        )

    if res.status_code != 200:
        raise ValueError("Agify")

    data = res.json()

    if data.get("age") is None:
        raise ValueError("Agify")

    return {
        "age": data["age"]
    }


async def fetch_country(name: str):
    async with httpx.AsyncClient() as client:
        res = await client.get(
            settings.NATIONALIZE_API_URL,
            params={"name": name}
        )
    if res.status_code != 200:
        raise ValueError("Nationalize")

    data = res.json()

    countries = data.get("country", [])
    if not countries:
        raise ValueError("Nationalize")

    return countries


# ---------------------------
# Main Service (CORE LOGIC)
# ---------------------------

async def create_profile(name: str):
    existing = await profile_collection.find_one({
        "name": {"$regex": f"^{name}$", "$options": "i"}
    })
    if existing:
        existing.pop("_id", None)
        return {
            "status": "success",
            "message": "Profile already exists",
            "data": existing
        }

    # 2. Fetch all APIs in parallel
    try:
        gender_data, age_data, country_data = await asyncio.gather(
            fetch_gender(name),
            fetch_age(name),
            fetch_country(name)
        )
    except ValueError as e:
        raise ValueError(str(e))

    # 3. Process age group
    age = age_data["age"]

    if age <= 12:
        age_group = "child"
    elif age <= 19:
        age_group = "teenager"
    elif age <= 59:
        age_group = "adult"
    else:
        age_group = "senior"

    # 4. Pick best country (highest probability)
    best_country = max(country_data, key=lambda x: x["probability"])

    # 5. Build profile object
    profile = {
        "id": str(uuid7()),
        "name": name,
        "gender": gender_data["gender"],
        "gender_probability": gender_data["probability"],
        "sample_size": gender_data["count"],
        "age": age,
        "age_group": age_group,
        "country_id": best_country["country_id"],
        "country_probability": best_country["probability"],
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    }

    # 6. Save to database
    await profile_collection.insert_one(profile)

    profile.pop("_id", None)
    # 7. Return response
    return {
        "status": "success",
        "data": profile
    }


# ---------------------------
# Get One Profile
# ---------------------------

async def get_profile(profile_id: str):
    async def get_profile(profile_id: str):
        profile = await profile_collection.find_one({"id": profile_id})

        if profile:
            profile.pop("_id", None)

        return profile
# ---------------------------
# Get Profiles (Filtering)
# ---------------------------

async def get_profiles(filters: dict):
    query = {}

    if "gender" in filters:
        query["gender"] = {"$regex": f"^{filters['gender']}$", "$options": "i"}

    if "country_id" in filters:
        query["country_id"] = {"$regex": f"^{filters['country_id']}$", "$options": "i"}

    if "age_group" in filters:
        query["age_group"] = {"$regex": f"^{filters['age_group']}$", "$options": "i"}

    data = await profile_collection.find(query).to_list(100)

    for item in data:
        item.pop("_id", None)

    return data


# ---------------------------
# Delete Profile
# ---------------------------

async def delete_profile(profile_id: str):
    result = await profile_collection.delete_one({"id": profile_id})
    return result.deleted_count