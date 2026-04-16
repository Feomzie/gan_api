from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.routes.profile_routes import router

app = FastAPI(title="Stero API")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"]
)

app.include_router(router)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
	error = exc.errors()[0]
	err_type = error.get("type")
	err_msg = error.get("msg")

	status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
	message = "Invalid type"

	if err_type == "missing" or "Missing or empty name" in err_msg:
		status_code = status.HTTP_400_BAD_REQUEST
		message = "Missing or empty name"

	elif "type" in err_type or "Invalid type" in err_msg:
		status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
		message = "Invalid type"

	return JSONResponse(
		status_code=status_code,
		content={
			"status": "error",
			"message": message
		}
	)
